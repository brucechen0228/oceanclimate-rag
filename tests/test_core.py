from rag.chunker import chunks
from rag.loader import load_documents
from visualizations.registry import catalog

def test_chunks():
    assert list(chunks('abcdefghij',5,2))==['abcde','defgh','ghij']
def test_drafts_excluded():
    assert all(not m.get('draft') for _,m in load_documents())
def test_catalog():
    assert isinstance(catalog(),dict)
