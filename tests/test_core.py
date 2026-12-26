import json
import pytest
from rag.chunker import chunks
from rag.loader import load_documents
from visualizations import registry

def test_chunks():
    assert list(chunks('abcdefghij', 5, 2)) == ['abcde', 'defgh', 'ghij']

def test_drafts_excluded():
    docs = list(load_documents())
    assert all(not m.get('draft') for _, m in docs)
    assert all(m.get('chapter') in ('ch2', 'ch3', 'ch4', 'global') for _, m in docs)

def test_ch2_documents_and_charts_linked():
    docs = list(load_documents())
    ch2_docs = [m for _, m in docs if m.get('chapter') == 'ch2']
    assert len(ch2_docs) == 4
    cat = registry.catalog()
    for m in ch2_docs:
        assert m.get('chart_ids')
        for cid in m['chart_ids']:
            assert cid in cat

def test_ch3_documents_and_charts_linked():
    ch3_docs = [m for _, m in load_documents() if m.get('chapter') == 'ch3']
    assert len(ch3_docs) == 8
    cat = registry.catalog()
    linked = {cid for m in ch3_docs for cid in m.get('chart_ids', [])}
    assert linked == {cid for cid, m in cat.items() if m.get('chapter') == 'ch3'}

def test_ch4_documents_and_charts_linked():
    ch4_docs = [m for _, m in load_documents() if m.get('chapter') == 'ch4']
    assert len(ch4_docs) == 7
    cat = registry.catalog()
    linked = {cid for m in ch4_docs for cid in m.get('chart_ids', [])}
    assert linked == {cid for cid, m in cat.items() if m.get('chapter') == 'ch4'}

def test_catalog():
    assert isinstance(registry.catalog(), dict)

def test_d3_html_asset_loading(tmp_path, monkeypatch):
    chart_dir = tmp_path / 'visualizations' / 'ch2' / 'sample_d3'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'index.html').write_text('<div>D3 Test</div>', encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'sample_d3',
        'title': 'Sample D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'height': 480,
        'draft': False,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    cat = registry.catalog()
    assert 'sample_d3' in cat
    payload = registry.render_asset('sample_d3')
    assert payload['id'] == 'sample_d3'
    assert payload['title'] == 'Sample D3'
    assert payload['format'] == 'd3-html'
    assert payload['height'] == 480
    assert 'D3 Test' in payload['html']
    with pytest.raises(ValueError, match='use render_asset'):
        registry.render('sample_d3')

def test_d3_html_default_height_and_draft_excluded(tmp_path, monkeypatch):
    active_dir = tmp_path / 'visualizations' / 'ch2' / 'active_d3'
    active_dir.mkdir(parents=True)
    (active_dir / 'index.html').write_text('<svg></svg>', encoding='utf-8')
    (active_dir / 'metadata.json').write_text(json.dumps({
        'id': 'active_d3',
        'title': 'Active D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
    }), encoding='utf-8')

    draft_dir = tmp_path / 'visualizations' / 'ch2' / 'draft_d3'
    draft_dir.mkdir(parents=True)
    (draft_dir / 'index.html').write_text('<svg></svg>', encoding='utf-8')
    (draft_dir / 'metadata.json').write_text(json.dumps({
        'id': 'draft_d3',
        'title': 'Draft D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'draft': True,
    }), encoding='utf-8')

    demo_dir = tmp_path / 'visualizations' / 'ch2' / 'demo_d3'
    demo_dir.mkdir(parents=True)
    (demo_dir / 'index.html').write_text('<svg></svg>', encoding='utf-8')
    (demo_dir / 'metadata.json').write_text(json.dumps({
        'id': 'demo_d3',
        'title': 'Demo D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'demo': True,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    cat = registry.catalog()
    assert list(cat.keys()) == ['active_d3']
    payload = registry.render_asset('active_d3')
    assert payload['height'] == registry.DEFAULT_D3_HEIGHT

def test_duplicate_chart_id_raises(tmp_path, monkeypatch):
    for name in ('chart_a', 'chart_b'):
        chart_dir = tmp_path / 'visualizations' / 'ch2' / name
        chart_dir.mkdir(parents=True)
        (chart_dir / 'index.html').write_text('<div></div>', encoding='utf-8')
        (chart_dir / 'metadata.json').write_text(json.dumps({
            'id': 'dup_id',
            'title': name,
            'chapter': 'ch2',
            'format': 'd3-html',
            'entrypoint': 'index.html',
        }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='Duplicate chart id: dup_id'):
        registry.catalog()

def test_path_traversal_rejected(tmp_path, monkeypatch):
    parent_dir = tmp_path / 'visualizations' / 'ch2'
    chart_dir = parent_dir / 'bad_chart'
    chart_dir.mkdir(parents=True)
    (parent_dir / 'secret.html').write_text('<div>secret</div>', encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'bad_chart',
        'title': 'Bad Chart',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': '../secret.html',
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='Invalid chart asset: bad_chart'):
        registry.catalog()

def test_unsupported_format_rejected(tmp_path, monkeypatch):
    chart_dir = tmp_path / 'visualizations' / 'ch2' / 'png_chart'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'plot.png').write_bytes(b'PNG')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'png_chart',
        'title': 'PNG Chart',
        'chapter': 'ch2',
        'format': 'png',
        'entrypoint': 'plot.png',
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    with pytest.raises(ValueError, match='Unsupported chart format'):
        registry.catalog()

def test_plotly_json_backward_compat(tmp_path, monkeypatch):
    chart_dir = tmp_path / 'visualizations' / 'ch2' / 'sample_plotly'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'figure.json').write_text(json.dumps({
        'data': [{'type': 'scatter', 'x': [2020, 2021], 'y': [25.1, 25.4]}],
        'layout': {'title': {'text': 'SST'}},
    }), encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'sample_plotly',
        'title': 'Sample Plotly',
        'chapter': 'ch2',
        'format': 'plotly-json',
        'entrypoint': 'figure.json',
        'draft': False,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    fig = registry.render('sample_plotly')
    assert len(fig.data) == 1
    payload = registry.render_asset('sample_plotly')
    assert payload['id'] == 'sample_plotly'
    assert payload['title'] == 'Sample Plotly'
    assert payload['format'] == 'plotly-json'
    assert 'data' in payload['figure']

def test_backend_chart_endpoints(tmp_path, monkeypatch):
    from fastapi import HTTPException
    from backend import main as backend_main

    chart_dir = tmp_path / 'visualizations' / 'ch2' / 'api_d3'
    chart_dir.mkdir(parents=True)
    (chart_dir / 'index.html').write_text('<div>API D3</div>', encoding='utf-8')
    (chart_dir / 'metadata.json').write_text(json.dumps({
        'id': 'api_d3',
        'title': 'API D3',
        'chapter': 'ch2',
        'format': 'd3-html',
        'entrypoint': 'index.html',
        'height': 600,
        'draft': False,
    }), encoding='utf-8')

    monkeypatch.setattr(registry, 'ROOT', tmp_path)
    items = backend_main.charts()
    assert len(items) == 1
    assert items[0]['id'] == 'api_d3'
    assert 'path' not in items[0]

    payload = backend_main.chart('api_d3')
    assert payload['format'] == 'd3-html'
    assert payload['height'] == 600
    assert 'API D3' in payload['html']

    with pytest.raises(HTTPException) as exc_info:
        backend_main.chart('nonexistent_chart')
    assert exc_info.value.status_code == 404

def test_chat_api_error_handling(monkeypatch):
    import httpx
    from fastapi import HTTPException
    from openai import (
        APIConnectionError,
        APITimeoutError,
        AuthenticationError,
        BadRequestError,
        NotFoundError,
        OpenAIError,
        PermissionDeniedError,
        RateLimitError,
    )
    from backend import main as backend_main

    req = httpx.Request('POST', 'https://api.example.com/v1/chat/completions')
    def resp(code):
        return httpx.Response(code, request=req)

    cases = [
        (AuthenticationError('sk-secret-key invalid', response=resp(401), body=None), 502, '金鑰'),
        (PermissionDeniedError('denied sk-secret-key', response=resp(403), body=None), 502, '權限'),
        (RateLimitError('quota exceeded', response=resp(429), body=None), 429, '額度'),
        (APITimeoutError(request=req), 504, '逾時'),
        (APIConnectionError(request=req), 502, 'OPENAI_BASE_URL'),
        (NotFoundError('model not found', response=resp(404), body=None), 502, '模型名稱'),
        (BadRequestError('bad params', response=resp(400), body=None), 502, '請求被拒'),
        (OpenAIError('The api_key client option must be set'), 502, '.env'),
    ]

    for err, expected_status, keyword in cases:
        def fake_ask(*args, _err=err, **kwargs):
            raise _err
        monkeypatch.setattr(backend_main, 'ask', fake_ask)
        with pytest.raises(HTTPException) as exc_info:
            backend_main.chat(backend_main.Query(question='測試問題', chapter='ch2'))
        assert exc_info.value.status_code == expected_status
        assert keyword in exc_info.value.detail
        assert 'sk-secret-key' not in exc_info.value.detail
        assert 'The api_key client option' not in exc_info.value.detail

def _make_fake_client(replies):
    from types import SimpleNamespace
    calls = []
    it = iter(replies)

    class _Completions:
        def create(self, **kwargs):
            calls.append(kwargs)
            content = next(it)
            return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])

    class _Client:
        def __init__(self):
            self.chat = SimpleNamespace(completions=_Completions())

    return _Client(), calls

def test_normalize_citations_formats():
    from rag.pipeline import normalize_citations

    assert normalize_citations('海平面上升 [S1, S2]。') == '海平面上升 [S1][S2]。'
    assert normalize_citations('海溫上升 [S1，S2] 與酸化 [S1、S2]。') == '海溫上升 [S1][S2] 與酸化 [S1][S2]。'
    assert normalize_citations('參考【S1】以及［S2］與【S1、S3】。') == '參考[S1]以及[S2]與[S1][S3]。'
    assert normalize_citations('非引用 [2024] 與【重點】保持原樣。') == '非引用 [2024] 與【重點】保持原樣。'

def test_ask_citation_normalization_and_retry(monkeypatch):
    from rag import pipeline

    hits = [
        {'document': 'knowledge/ch2/sea_level_rise.md', 'chapter': 'ch2', 'title': '海平面', 'text': '上升 2.2 mm/yr', 'chart_ids': ['taiwan_sea_level_vlm']},
        {'document': 'knowledge/ch2/ocean_warming_acidification.md', 'chapter': 'ch2', 'title': '海洋', 'text': '增溫 0.23°C/10年', 'chart_ids': ['taiwan_surrounding_seas']},
    ]
    monkeypatch.setattr(pipeline, 'retrieve', lambda q, c=None: hits)
    monkeypatch.setattr(pipeline, 'catalog', lambda: {'taiwan_sea_level_vlm': {}, 'taiwan_surrounding_seas': {}})

    # Case 1: relaxed citation formats converted in returned answer
    client, calls = _make_fake_client(['臺灣海平面上升 [S1, S2] 且【S1】顯示下陷。'])
    monkeypatch.setattr(pipeline, 'openai_client', lambda: client)
    res = pipeline.ask('海平面變化', 'ch2')
    assert res['answer'] == '臺灣海平面上升 [S1][S2] 且[S1]顯示下陷。'
    assert {s['id'] for s in res['sources']} == {'S1', 'S2'}
    assert res['chart_ids'] == ['taiwan_sea_level_vlm', 'taiwan_surrounding_seas']
    assert len(calls) == 1

    # Case 2: first reply has no citation, retry succeeds and includes allowed IDs
    client, calls = _make_fake_client(['這是一段漏掉引用的回答。', '修正後補上引用［S1］。'])
    monkeypatch.setattr(pipeline, 'openai_client', lambda: client)
    res = pipeline.ask('海平面變化', 'ch2')
    assert len(calls) == 2
    assert '[S1]' in calls[1]['messages'][-1]['content']
    assert '[S2]' in calls[1]['messages'][-1]['content']
    assert res['answer'] == '修正後補上引用[S1]。'
    assert [s['id'] for s in res['sources']] == ['S1']
    assert res['chart_ids'] == ['taiwan_sea_level_vlm']

    # Case 3: both attempts cite non-existent IDs -> fail cleanly
    client, calls = _make_fake_client(['依據 [S9] 顯示。', '再次依據【S1, S99】。'])
    monkeypatch.setattr(pipeline, 'openai_client', lambda: client)
    res = pipeline.ask('海平面變化', 'ch2')
    assert len(calls) == 2
    assert res['answer'] == '未能產生具有效引用的回答，請重新提問。'
    assert res['sources'] == []
    assert res['chart_ids'] == []

def test_chunks_headings_paragraphs_and_no_empty_heading_chunks():
    md = (
        '# 第一節\n\n'
        '## 海平面\n\n'
        '### 南部\n\n'
        '東石站地層下陷達 -31.0 mm/yr。這是第一段內容。\n\n'
        '箔子寮站地層下陷達 -26.8 mm/yr。這是第二段內容。\n\n'
        '### 北部\n\n'
        '基隆站海平面上升 2.7 mm/yr。\n'
    )
    out = list(chunks(md, size=80, overlap=10))
    assert len(out) >= 2
    for c in out:
        assert len(c) <= 80
        # No heading-only chunk: must have body text beyond the heading line
        lines = [ln for ln in c.splitlines() if ln.strip()]
        assert len(lines) >= 2
    assert any(c.startswith('# 第一節 > ## 海平面 > ### 南部\n\n') for c in out)
    assert any(c.startswith('# 第一節 > ## 海平面 > ### 北部\n\n') for c in out)
    assert not any(c.strip() in ('# 第一節', '# 第一節 > ## 海平面') for c in out)

def test_chunks_table_preserves_rows_and_repeats_header():
    header = '| 測站 | 趨勢 (mm/yr) |\n| --- | --- |'
    rows = [f'| 測站{i:02d} | -{i}.5 |' for i in range(1, 12)]
    md = '## 潮位站數據\n\n' + header + '\n' + '\n'.join(rows) + '\n'
    out = list(chunks(md, size=140, overlap=20))
    assert len(out) >= 2
    for c in out:
        assert len(c) <= 140
        assert c.startswith('## 潮位站數據\n\n')
        assert header in c
        # Every data row line in chunk must be a complete markdown table row
        for ln in c.splitlines():
            if ln.startswith('| 測站'):
                assert ln.endswith(' |')
    # Every original row appears in full in some chunk
    for r in rows:
        assert any(r in c for c in out)

def test_chunks_plain_pdf_text_and_real_ch2_docs():
    # Plain text without headings or punctuation (PDF-like)
    pdf_text = '臺灣海峽海溫觀測紀錄' * 30
    pdf_chunks = list(chunks(pdf_text, size=80, overlap=15))
    assert len(pdf_chunks) > 1
    assert all(len(c) <= 80 for c in pdf_chunks)
    assert pdf_chunks[0][-15:] == pdf_chunks[1][:15]

    # All real ch2 docs chunk cleanly within size=1200 with no heading-only chunks
    for body, _ in load_documents():
        doc_chunks = list(chunks(body, size=1200, overlap=200))
        assert doc_chunks
        for c in doc_chunks:
            assert len(c) <= 1200
            non_empty = [ln for ln in c.splitlines() if ln.strip()]
            assert len(non_empty) >= 2 or not non_empty[0].startswith('#')

def test_relevance_threshold_filtering_and_no_llm_call(monkeypatch):
    from rag import config, pipeline, vector_store

    class _FakeCollection:
        def count(self):
            return 2
        def query(self, **kwargs):
            return {
                'documents': [['相關內容', '無關內容']],
                'metadatas': [[
                    {'details': json.dumps({'document': 'knowledge/ch2/sea_level_rise.md', 'chapter': 'ch2', 'title': '海平面', 'chart_ids': []})},
                    {'details': json.dumps({'document': 'knowledge/ch2/season_shift.md', 'chapter': 'ch2', 'title': '季節', 'chart_ids': []})},
                ]],
                'distances': [[0.25, 0.82]],
            }

    monkeypatch.setattr(vector_store, 'collection', lambda: _FakeCollection())
    monkeypatch.setattr(vector_store, 'embed', lambda texts: [[0.1, 0.2]])

    # Without threshold -> returns both
    monkeypatch.setattr(config, 'MAX_DISTANCE', None)
    assert len(vector_store.retrieve('海平面')) == 2

    # With threshold 0.5 -> keeps only distance <= 0.5
    monkeypatch.setattr(config, 'MAX_DISTANCE', 0.5)
    filtered = vector_store.retrieve('海平面')
    assert len(filtered) == 1
    assert filtered[0]['distance'] == 0.25

    # Explicit max_distance=None overrides config (used by scripts/calibrate.py)
    assert len(vector_store.retrieve('海平面', max_distance=None)) == 2

    # Threshold 0.1 filters everything -> ask() must NOT call chat model and returns not-found message
    monkeypatch.setattr(config, 'MAX_DISTANCE', 0.1)
    chat_called = {'count': 0}
    def fail_if_called():
        chat_called['count'] += 1
        raise AssertionError('Chat model should not be called when all hits are filtered out')
    monkeypatch.setattr(pipeline, 'openai_client', fail_if_called)
    monkeypatch.setattr(pipeline, 'has_index', lambda: True)
    res = pipeline.ask('推薦台南美食', 'ch2')
    assert chat_called['count'] == 0
    assert res['answer'] == '知識庫中找不到與此問題相關的資料。'
    assert res['sources'] == []
    assert res['chart_ids'] == []

    # Empty index -> preserves build-index message
    monkeypatch.setattr(pipeline, 'has_index', lambda: False)
    res_empty = pipeline.ask('推薦台南美食', 'ch2')
    assert '建立索引' in res_empty['answer']

def test_followup_rewrite_and_history_rules(monkeypatch):
    from fastapi.testclient import TestClient
    from backend import main as backend_main
    from rag import pipeline

    hits = [
        {'document': 'knowledge/ch2/sea_level_rise.md', 'chapter': 'ch2', 'title': '海平面', 'text': '南部東石下陷 -31.0 mm/yr', 'chart_ids': ['taiwan_sea_level_vlm']},
    ]
    retrieved_queries = []
    def fake_retrieve(query, chapter=None):
        retrieved_queries.append((query, chapter))
        return hits

    monkeypatch.setattr(pipeline, 'retrieve', fake_retrieve)
    monkeypatch.setattr(pipeline, 'catalog', lambda: {'taiwan_sea_level_vlm': {}})

    # Case 1: with history -> rewrites follow-up, strips old [S1] tags, passes rewritten query to retrieve & answer, keeps history out of evidence
    client, calls = _make_fake_client([
        '臺灣南部的海平面上升與地層下陷情形如何？',
        '臺灣南部東石地層下陷達 -31.0 mm/yr [S1]。',
    ])
    monkeypatch.setattr(pipeline, 'openai_client', lambda: client)

    history = [
        {'question': '臺灣的海平面上升情形？', 'answer': '全臺平均上升 2.2 mm/yr [S1, S2]，部分區域抬升【S3】。'},
    ]
    res = pipeline.ask('那南部呢？', 'ch2', history=history)
    assert len(calls) == 2
    # Old citation markers must be stripped before sending history to rewriter
    rewrite_payload = json.loads(calls[0]['messages'][1]['content'])
    assert '[S1' not in rewrite_payload['history'][0]['answer']
    assert '【S3】' not in rewrite_payload['history'][0]['answer']
    assert 'S2' not in rewrite_payload['history'][0]['answer']
    # Both retrieve() and answer call receive the rewritten question
    assert retrieved_queries == [('臺灣南部的海平面上升與地層下陷情形如何？', 'ch2')]
    answer_payload = json.loads(calls[1]['messages'][1]['content'])
    assert answer_payload['question'] == '臺灣南部的海平面上升與地層下陷情形如何？'
    assert 'history' not in answer_payload
    assert all('全臺平均上升' not in e['text'] for e in answer_payload['evidence'])
    assert res['chart_ids'] == ['taiwan_sea_level_vlm']

    # Case 2: empty history -> skips rewrite (only 1 LLM call)
    retrieved_queries.clear()
    client, calls = _make_fake_client(['臺灣海平面上升 2.2 mm/yr [S1]。'])
    monkeypatch.setattr(pipeline, 'openai_client', lambda: client)
    pipeline.ask('臺灣海平面上升情形？', 'ch2', history=[])
    assert len(calls) == 1
    assert retrieved_queries == [('臺灣海平面上升情形？', 'ch2')]

    # Case 3: blank rewrite result -> falls back to original question
    retrieved_queries.clear()
    client, calls = _make_fake_client(['   ', '回答內容 [S1]。'])
    monkeypatch.setattr(pipeline, 'openai_client', lambda: client)
    pipeline.ask('那南部呢？', 'ch2', history=history)
    assert retrieved_queries == [('那南部呢？', 'ch2')]

    # Case 4: FastAPI /api/chat rejects > 3 history turns with HTTP 422
    test_client = TestClient(backend_main.app)
    too_many = [{'question': f'Q{i}', 'answer': f'A{i}'} for i in range(4)]
    resp = test_client.post('/api/chat', json={'question': '追問', 'chapter': 'ch2', 'history': too_many})
    assert resp.status_code == 422
