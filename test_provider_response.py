import json, io, urllib.error
import pytest
import gateway

class Reply(io.BytesIO): pass

def test_groq_reasoning_configuration(monkeypatch):
 class Opener:
  def open(self, req, timeout):
   p=json.loads(req.data); assert p['max_completion_tokens']==800 and p['reasoning_effort']=='low' and p['include_reasoning'] is False
   assert 'max_tokens' not in p
   return Reply(json.dumps({'choices':[{'message':{'content':'A factual draft.'},'finish_reason':'stop'}],'usage':{'total_tokens':100}}).encode())
 monkeypatch.setattr(gateway.urllib.request,'build_opener',lambda *a:Opener())
 assert gateway.provider_call('https://api.groq.com/openai/v1','fake','openai/gpt-oss-20b','prompt',{})==('A factual draft.',100)

@pytest.mark.parametrize('status',[400,401,403,404,429,503])
def test_safe_http_errors(monkeypatch,status):
 class Opener:
  def open(self,req,timeout): raise urllib.error.HTTPError(req.full_url,status,'secret',{},io.BytesIO(b'private payload'))
 monkeypatch.setattr(gateway.urllib.request,'build_opener',lambda *a:Opener())
 with pytest.raises(gateway.ProviderFailure) as e: gateway.provider_call('https://api.groq.com/openai/v1','fake','openai/gpt-oss-20b','prompt',{})
 assert str(status) in e.value.message and 'private payload' not in e.value.message and 'secret' not in e.value.message

@pytest.mark.parametrize('content,finish',[(None,'stop'),('','length'),('partial','length')])
def test_empty_or_truncated_output(monkeypatch,content,finish):
 class Opener:
  def open(self,req,timeout): return Reply(json.dumps({'choices':[{'message':{'content':content},'finish_reason':finish}]}).encode())
 monkeypatch.setattr(gateway.urllib.request,'build_opener',lambda *a:Opener())
 with pytest.raises(gateway.ProviderFailure): gateway.provider_call('https://api.groq.com/openai/v1','fake','openai/gpt-oss-20b','prompt',{})
