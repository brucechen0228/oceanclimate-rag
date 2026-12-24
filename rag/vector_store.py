import json, hashlib
from . import config
from .config import ROOT, EMBEDDING, openai_client

_UNSET = object()

def collection():
    import chromadb
    client = chromadb.PersistentClient(path=str(ROOT/'storage'/'chroma'))
    return client.get_or_create_collection('ocean_'+hashlib.sha256(EMBEDDING.encode()).hexdigest()[:12], embedding_function=None, metadata={'hnsw:space':'cosine'})

def embed(texts):
    return [x.embedding for x in openai_client().embeddings.create(model=EMBEDDING,input=texts).data]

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

def has_index():
    return collection().count() > 0

def retrieve(query, chapter=None, k=5, max_distance=_UNSET):
    c = collection()
    if not c.count():
        return []
    opts = {'where': {'chapter': {'$in': [chapter, 'global']}}} if chapter else {}
    result = c.query(query_embeddings=embed([query]), n_results=min(k, c.count()), **opts)
    hits = [
        dict(json.loads(m['details']), text=t, distance=d)
        for t, m, d in zip(result['documents'][0], result['metadatas'][0], result['distances'][0])
    ]
    limit = config.MAX_DISTANCE if max_distance is _UNSET else max_distance
    if limit is not None:
        hits = [h for h in hits if h['distance'] <= limit]
    return hits
