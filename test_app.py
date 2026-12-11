from fastapi.testclient import TestClient
from app import app,analyse
c=TestClient(app)
R='Alex Morgan\nalex@example.com\nSKILLS\nPython, SQL\nEXPERIENCE\nDeveloped applications with Python.'
J='Python, SQL and Docker required.'
def test_match():
 d=analyse(R,J); assert 'Docker' in d['missing']; assert 'Python' in d['matched']; assert 0<=d['score']<=100

def test_exports_roundtrip():
 for f in ['pdf','docx','txt']:
  r=c.post('/api/export/'+f,json={'resume':R}); assert r.status_code==200
  p=c.post('/api/parse',files={'file':('resume.'+f,r.content)}); assert p.status_code==200; assert 'Python' in p.json()['text']; assert 'Alex Morgan' in p.json()['text']

def test_invalid():
 assert c.post('/api/analyse',json={'resume':'','job':J}).status_code==400
 assert c.post('/api/parse',files={'file':('x.exe',b'bad')}).status_code==400

def test_home(): assert c.get('/').status_code==200

def test_all_templates():
 names=c.get('/api/templates').json(); assert len(names)==12
 for name in names:
  for fmt in ['pdf','docx']:
   out=c.post('/api/export/'+fmt,json={'resume':R,'template':name}); assert out.status_code==200
   parsed=c.post('/api/parse',files={'file':('test.'+fmt,out.content)}); assert parsed.status_code==200; assert 'Alex Morgan' in parsed.json()['text']; assert 'Python' in parsed.json()['text']

def test_alias_similarity():
 from upgrade import semantic
 assert semantic('Amazon Web Services','AWS')==100
 assert semantic('Python','Docker')==0
 assert 'semantic' in analyse(R,J)

def test_ai_unconfigured(monkeypatch):
 monkeypatch.delenv('CAREERLINT_AI_URL',raising=False); monkeypatch.delenv('CAREERLINT_AI_MODEL',raising=False)
 assert c.post('/api/ai',json={'resume':R,'consent':True}).status_code==503
 assert c.post('/api/ai',json={'resume':R,'task':'invalid'}).status_code==400
