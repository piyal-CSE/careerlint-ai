from fastapi.testclient import TestClient
from app import app

def test_local_workspace_unchanged():
    c=TestClient(app)
    assert 'id="view"' in c.get('/').text
    assert 'Build my resume' in c.get('/landing.html').text

def test_hosted_landing(monkeypatch):
    monkeypatch.setenv('CAREERLINT_MODE','hosted')
    monkeypatch.setenv('CAREERLINT_ORIGIN','https://demo.example')
    c=TestClient(app,base_url='https://demo.example')
    assert 'Build my resume' in c.get('/').text
    assert c.head('/').status_code==200
    assert 'id="view"' in c.get('/index.html').text
    for path in ('/landing.css','/landing.js','/brand.svg'):
        assert c.get(path).status_code==200
    assert c.post('/api/ai',json={}).status_code==403
