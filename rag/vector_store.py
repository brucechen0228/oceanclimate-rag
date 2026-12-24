import json, hashlib
from .config import ROOT, EMBEDDING

def collection():
    import chromadb
    client = chromadb.PersistentClient(path=str(ROOT/'storage'/'chroma'))
    return client.get_or_create_collection('ocean_'+hashlib.sha256(EMBEDDING.encode()).hexdigest()[:12], embedding_function=None, metadata={'hnsw:space':'cosine'})

def embed(texts):
    from openai import OpenAI
    return [x.embedding for x in OpenAI().embeddings.create(model=EMBEDDING,input=texts).data]

def rebuild():
    from .loader import load_documents
    from .chunker import chunks
    rows=[]
    for body,meta in load_documents():
        for i,chunk in enumerate(chunks(body)):
            key=hashlib.sha256(f"{meta['document']}:{meta.get('page',0)}:{i}".encode()).hexdigest()
            rows.append((key,chunk,{'chapter':meta['chapter'],'details':json.dumps(meta,ensure_ascii=False,default=str)}))
    c=collection(); old=set(c.get()['ids'])
    for i in range(0,len(rows),64):
        batch=rows[i:i+64]; ids,docs,metas=map(list,zip(*batch))
        c.upsert(ids=ids,documents=docs,metadatas=metas,embeddings=embed(docs))
    stale=list(old-{r[0] for r in rows})
    if stale: c.delete(ids=stale)
    return len(rows)

def retrieve(query,chapter=None,k=5):
    c=collection()
    if not c.count(): return []
    opts={'where':{'chapter':{'$in':[chapter,'global']}}} if chapter else {}
    result=c.query(query_embeddings=embed([query]),n_results=min(k,c.count()),**opts)
    return [dict(json.loads(m['details']),text=t,distance=d) for t,m,d in zip(result['documents'][0],result['metadatas'][0],result['distances'][0])]
