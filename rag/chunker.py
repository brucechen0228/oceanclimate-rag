def chunks(text, size=1200, overlap=200):
    if not 0 <= overlap < size: raise ValueError('Invalid overlap')
    text = text.strip()
    for start in range(0,len(text),size-overlap):
        yield text[start:start+size]
        if start+size >= len(text): break
