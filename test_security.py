import pytest, concurrent.futures
from fastapi.testclient import TestClient
from fastapi import HTTPException
import gateway as g
from app import app
@pytest.fixture
def client(tmp_path,monkeypatch):
 for k in ('PUBLIC','REDIS_URL','TURNSTILE_SECRET','SMTP_HOST','AI_URL','AI_KEY','ADMIN_EMAIL'): monkeypatch.delenv('CAREERLINT_'+k,raising=False)
 monkeypatch.setenv('CAREERLINT_DB',str(tmp_path/'test.sqlite3')); monkeypatch.setenv('CAREERLINT_AI_KEY','fake'); monkeypatch.setenv('CAREERLINT_ADMIN_EMAIL','admin@example.com')
 return TestClient(app)
def signup(c,monkeypatch,email='admin@example.com'):
 code=[]; monkeypatch.setattr(g,'send_code',lambda e,v:code.append(v)); p={'email':email,'password':'strong-password-123'}
 assert c.post('/api/auth/register',json=p).status_code==200
 assert c.post('/api/auth/login',json=p).status_code==200
 assert c.post('/api/auth/verify',json={'email':email,'code':code[0]}).status_code==200
 assert c.post('/api/auth/verify',json={'email':email,'code':code[0]}).status_code==400
 return p
def test_auth_quota_and_switch(client,monkeypatch):
 p={'resume':'Alex\nPython developer','task':'letter','consent':True}
 assert client.post('/api/ai',json=p).status_code==403
 signup(client,monkeypatch); monkeypatch.setattr(g,'provider_call',lambda *args:('Python developer with 99 years.',200))
 assert client.get('/api/account').json()['daily']==5
 r=client.post('/api/ai',json=p); assert r.status_code==200; assert r.json()['flags']
 assert client.get('/api/account').json()['daily']==2
 assert client.post('/api/ai',json=p).status_code==429
 assert client.get('/api/admin').status_code==200
 assert client.post('/api/admin/switch',json={'enabled':False}).status_code==200
 assert client.post('/api/ai',json=p).status_code==503
 assert client.post('/api/auth/logout',json={}).status_code==200
 assert client.get('/api/admin').status_code==401
def test_atomic_concurrency(client):
 def attempt(i):
  try: g.reserve([('a',1,5,60),('b',2,100,60)]); return True
  except HTTPException as e: assert e.status_code==429; return False
 with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool: assert sum(pool.map(attempt,range(30)))==5
 assert g.counter('a')==5 and g.counter('b')==10
def test_public_fails_closed(client,monkeypatch):
 monkeypatch.setenv('CAREERLINT_PUBLIC','1'); monkeypatch.setenv('CAREERLINT_ORIGIN','https://example.com')
 assert client.post('/api/auth/register',json={'email':'a@b.com','password':'abcdefghijk'}).status_code==503
 assert client.post('/api/ai',json={'provider':'ollama','resume':'abc','consent':True}).status_code==403
def test_cross_origin(client):
 assert client.post('/api/auth/logout',headers={'Origin':'https://evil.example'},json={}).status_code==403
def test_privacy():
 s=g.redact('Email: alex@example.com\nPhone: +1 234 567 8901\nHome address: 10 Main St'); assert 'alex@example.com' not in s and 'Main St' not in s and '567' not in s
 assert g.fact_flags('Built 50 apps','Built 2 apps')==['Unverified number: 50']
def test_redis_failure(client,monkeypatch):
 monkeypatch.setenv('CAREERLINT_REDIS_URL','redis://invalid'); monkeypatch.setattr(g,'redis_client',lambda: (_ for _ in ()).throw(OSError()))
 with pytest.raises(HTTPException) as e: g.reserve([('a',1,2,60)])
 assert e.value.status_code==503
def test_unverified_and_nonadmin(client,monkeypatch):
 monkeypatch.setattr(g,'send_code',lambda *x:None); p={'email':'someone@example.com','password':'strong-password-123'}
 assert client.post('/api/auth/register',json=p).status_code==200; assert client.post('/api/auth/login',json=p).status_code==200
 assert client.get('/api/admin').status_code==403
 assert client.post('/api/ai',json={'resume':'Python','consent':True}).status_code==403
def test_inflight_lock(client):
 with g.inference_lock('abc'):
  with pytest.raises(HTTPException) as e:
   with g.inference_lock('abc'): pass
  assert e.value.status_code==429
 with g.inference_lock('abc'): pass

def test_real_redis_optional(client,monkeypatch):
 import os,uuid
 url=os.getenv('TEST_REDIS_URL')
 if not url: pytest.skip('Set TEST_REDIS_URL for a real Redis integration test')
 monkeypatch.setenv('CAREERLINT_REDIS_URL',url); k='test:'+uuid.uuid4().hex
 def attempt(i):
  try: g.reserve([(k,1,5,60),(k+':b',2,100,60)]); return True
  except HTTPException as e: assert e.status_code==429; return False
 with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool: assert sum(pool.map(attempt,range(30)))==5
 assert g.counter(k)==5 and g.counter(k+':b')==10
 g.redis_client().delete(k,k+':b')

def test_resend_expired_code_and_login(client,monkeypatch):
 codes=[];monkeypatch.setattr(g,'send_code',lambda e,v:codes.append(v))
 p={'email':'test@example.com','password':'long-password-123'}
 assert client.get('/api/account').json()['local_verification'] is True
 assert client.post('/api/auth/register',json={**p,'password':'short'}).status_code==422
 assert client.post('/api/auth/register',json=p).status_code==200
 assert client.post('/api/auth/register',json=p).status_code==409
 with g.db() as c: c.execute('UPDATE users SET expires=0')
 assert client.post('/api/auth/verify',json={'email':p['email'],'code':codes[0]}).status_code==400
 assert client.post('/api/auth/resend',json={'email':p['email']}).status_code==200
 assert len(codes)==2
 assert client.post('/api/auth/verify',json={'email':p['email'],'code':codes[0]}).status_code==400
 assert client.post('/api/auth/verify',json={'email':p['email'],'code':' '+codes[1]+' '}).status_code==200
 assert client.post('/api/auth/login',json={**p,'password':'wrong-password-123'}).status_code==401
 r=client.post('/api/auth/login',json=p);assert r.status_code==200;assert 'HttpOnly' in r.headers['set-cookie']
 assert client.get('/api/account').json()['verified'] is True
 assert client.post('/api/auth/resend',json={'email':p['email']}).status_code==200;assert len(codes)==2
 assert client.post('/api/auth/logout',json={}).status_code==200
 assert 'email' not in client.get('/api/account').json()

def test_resend_does_not_disclose_unknown_account(client,monkeypatch):
 codes=[];monkeypatch.setattr(g,'send_code',lambda e,v:codes.append(v))
 assert client.post('/api/auth/resend',json={'email':'unknown@example.com'}).status_code==200
 assert not codes
