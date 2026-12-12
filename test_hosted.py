import pytest
from fastapi.testclient import TestClient
from app import app
import gateway

@pytest.fixture
def hosted(monkeypatch):
    monkeypatch.setenv('CAREERLINT_MODE','hosted')
    monkeypatch.setenv('CAREERLINT_ORIGIN','https://demo.example')
    monkeypatch.setenv('CAREERLINT_AI_KEY','must-not-be-used')
    monkeypatch.setenv('CAREERLINT_ALLOW_OLLAMA','1')
    monkeypatch.setattr(gateway,'provider_call',lambda *a: pytest.fail('Unexpected provider call'))
    return TestClient(app,base_url='https://demo.example')

def test_hosted_core(hosted):
    assert hosted.get('/').status_code==200
    assert hosted.get('/healthz').json()=={'status':'ok'}
    assert len(hosted.get('/api/templates').json())==12
    assert hosted.post('/api/analyse',json={'resume':'Python developer','job':'Python'}).status_code==200
    assert hosted.post('/api/parse',files={'file':('cv.txt',b'Python developer')}).json()['text']=='Python developer'
    for fmt in ('pdf','docx','txt'):
        assert hosted.post('/api/export/'+fmt,json={'resume':'Alex Morgan\nSkills\nPython'}).status_code==200
    a=hosted.get('/api/account').json()
    assert a['mode']=='hosted' and not any(a[k] for k in ('shared_available','local_available','auth_available','byok_available'))

def test_hosted_blocks_sensitive_routes(hosted):
    for path in ('auth/register','auth/login','auth/logout','auth/verify','auth/resend','admin/switch','ai','ai/'):
        assert hosted.post('/api/'+path,json={}).status_code==403
    assert hosted.get('/api/admin').status_code==403
    assert hosted.post('/api/ai',json={'provider':'groq','api_key':'fake','resume':'Python','consent':True}).status_code==403

def test_hosted_origin_and_size(hosted):
    assert hosted.get('/',headers={'Host':'evil.example'}).status_code==403
    assert hosted.post('/api/analyse',headers={'Origin':'https://evil.example'},json={}).status_code==403
    assert hosted.post('/api/analyse',content=b'x'*256001).status_code==413
    assert hosted.post('/api/analyse',headers={'content-length':'invalid'},content=b'x').status_code==400
    assert hosted.post('/api/export/pdf',json={'resume':'a'*30001}).status_code==413

def test_hosted_rate_limit(hosted):
    # New middleware instance per application startup is not guaranteed across TestClients.
    # Use an independent client IP and advance the fixed window for isolation.
    import hosted as h
    from unittest.mock import patch
    with patch.object(h.time,'monotonic',return_value=999999999):
        for _ in range(15): assert hosted.post('/api/analyse',json={'resume':'Python','job':'Python'}).status_code==200
        assert hosted.post('/api/analyse',json={'resume':'Python','job':'Python'}).status_code==429
