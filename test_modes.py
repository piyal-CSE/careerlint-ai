from fastapi.testclient import TestClient
from app import app
import gateway as g
import pytest

@pytest.fixture
def client(monkeypatch):
    for name in ('PUBLIC','MODE','REDIS_URL','AI_KEY','AI_URL','SMTP_HOST','TURNSTILE_SECRET','ALLOW_OLLAMA'):
        monkeypatch.delenv('CAREERLINT_'+name,raising=False)
    return TestClient(app)

def test_default_demo_core_tools(client):
    a=client.get('/api/account').json()
    assert a['mode']=='demo' and not a['shared_available'] and 'email' not in a
    assert client.get('/').status_code==200
    assert len(client.get('/api/templates').json())==12
    assert client.post('/api/analyse',json={'resume':'Python developer','job':'Python required'}).status_code==200

def test_demo_blocks_shared_even_with_key(client,monkeypatch):
    monkeypatch.setenv('CAREERLINT_AI_KEY','fake')
    monkeypatch.setattr(g,'provider_call',lambda *args: pytest.fail('Shared call must not be made'))
    assert not client.get('/api/account').json()['shared_available']
    assert client.post('/api/ai',json={'resume':'Python developer','consent':True}).status_code==503

def test_demo_byok_guest_and_quota(client,monkeypatch):
    def provider(base,key,*args):
        assert base=='https://api.groq.com/openai/v1' and key=='personal-test-key'
        return 'Python developer', 100
    monkeypatch.setattr(g,'provider_call',provider)
    payload={'resume':'Python developer','provider':'groq','api_key':'personal-test-key','consent':True}
    assert client.post('/api/ai',json=payload).status_code==200
    assert client.post('/api/ai',json=payload).status_code==200
    assert client.post('/api/ai',json=payload).status_code==429

def test_demo_ollama_guest(client,monkeypatch):
    def provider(base,key,*args):
        assert base=='http://127.0.0.1:11434/v1' and not key
        return 'Python developer', 100
    monkeypatch.setattr(g,'provider_call',provider)
    assert client.post('/api/ai',json={'resume':'Python developer','provider':'ollama','consent':True}).status_code==200

def test_development_requires_verified_cloud_account(client,monkeypatch):
    monkeypatch.setenv('CAREERLINT_MODE','development')
    monkeypatch.setenv('CAREERLINT_AI_KEY','fake')
    assert client.get('/api/account').json()['shared_available']
    assert client.post('/api/ai',json={'resume':'Python developer','provider':'groq','api_key':'fake','consent':True}).status_code==403

def test_production_mode_and_legacy_override(client,monkeypatch):
    monkeypatch.setenv('CAREERLINT_MODE','production')
    assert g.public()
    monkeypatch.setenv('CAREERLINT_MODE','demo')
    monkeypatch.setenv('CAREERLINT_PUBLIC','1')
    assert g.mode()=='production'
    assert client.post('/api/ai',json={'resume':'Python developer','provider':'ollama','consent':True}).status_code==403

def test_invalid_mode(client,monkeypatch):
    monkeypatch.setenv('CAREERLINT_MODE','invalid')
    with pytest.raises(RuntimeError): g.mode()
