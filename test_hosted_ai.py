import pytest
from fastapi.testclient import TestClient
from app import app
import gateway
KEY='gsk_'+'a'*32
@pytest.fixture
def ai(monkeypatch):
    monkeypatch.setenv('CAREERLINT_MODE','hosted')
    monkeypatch.setenv('CAREERLINT_ORIGIN','https://demo.example')
    monkeypatch.setenv('CAREERLINT_HOSTED_BYOK','1')
    monkeypatch.setenv('CAREERLINT_AI_KEY','shared-secret-never-used')
    monkeypatch.setattr(gateway,'_hosted_windows',{})
    monkeypatch.setattr(gateway,'_hosted_active',False)
    monkeypatch.setattr(app,'middleware_stack',None)
    with TestClient(app,base_url='https://demo.example',headers={'Origin':'https://demo.example'}) as client: yield client
def body(**kw): return dict({'resume':'Alex Morgan\nEmail: alex@example.com\nPython developer','provider':'groq','api_key':KEY,'consent':True,'task':'summary'},**kw)
def test_personal_key_only(ai,monkeypatch):
    def mock(base,key,model,prompt,data):
        assert base=='https://api.groq.com/openai/v1' and key==KEY and model=='openai/gpt-oss-20b'
        assert 'alex@example.com' not in data['resume'] and 'Alex Morgan' not in data['resume']
        return 'Python developer with 42 years of experience.',100
    monkeypatch.setattr(gateway,'provider_call',mock)
    assert ai.get('/api/account').json()['byok_available']
    d=ai.post('/api/ai',json=body()); assert d.status_code==200,d.text
    assert d.json()['flags']
    assert ai.post('/api/ai',json=body(provider='shared')).status_code==403
    assert ai.post('/api/ai',json=body(provider='ollama')).status_code==403
    assert ai.post('/api/auth/register',json={}).status_code==403
    assert ai.post('/api/ai',json=body(model='unapproved')).status_code==403
    assert ai.post('/api/ai',json=body(consent=False)).status_code==400
    assert ai.post('/api/ai',json=body(),headers={'Origin':'https://evil.example'}).status_code==403

def test_rate_and_kill(ai,monkeypatch):
    monkeypatch.setattr(gateway,'provider_call',lambda *args:('Python developer',100))
    assert ai.post('/api/ai',json=body()).status_code==200
    assert ai.post('/api/ai',json=body()).status_code==200
    assert ai.post('/api/ai',json=body()).status_code==429
    monkeypatch.setenv('CAREERLINT_HOSTED_BYOK','0')
    assert ai.post('/api/ai',json=body()).status_code==403

def test_failed_requests_charge_allowance(ai,monkeypatch):
    def fail(*args): raise RuntimeError('sensitive upstream detail')
    monkeypatch.setattr(gateway,'provider_call',fail)
    for _ in range(2):
        result=ai.post('/api/ai',json=body()); assert result.status_code==502
        assert 'sensitive upstream detail' not in result.text and KEY not in result.text
    assert ai.post('/api/ai',json=body()).status_code==429

def test_hosted_daily_limit(ai,monkeypatch):
    monkeypatch.setattr(gateway,'provider_call',lambda *args:('Python developer',100))
    # Advance the clock across minute windows on the same UTC day.
    start=1800000000//86400*86400+3600
    now=[start]
    monkeypatch.setattr(gateway.time,'time',lambda:now[0])
    for _ in range(5):
        result=ai.post('/api/ai',json=body()); assert result.status_code==200,result.text
        now[0]+=61
    assert ai.post('/api/ai',json=body()).status_code==429
    now[0]+=86400
    assert ai.post('/api/ai',json=body()).status_code==200

def test_hosted_requires_origin_and_valid_key(ai,monkeypatch):
    monkeypatch.setattr(gateway,'provider_call',lambda *args:pytest.fail('unexpected provider call'))
    assert ai.post('/api/ai',json=body(),headers={'Origin':''}).status_code==403
    assert ai.post('/api/ai',json=body(api_key='invalid')).status_code==400
    assert ai.post('/api/ai',json=body(resume='x'*10000)).status_code==413
