"""Optional browser regression, with FastAPI TestClient transport (no listening port)."""
import os, tempfile
from playwright.sync_api import sync_playwright
from fastapi.testclient import TestClient
from app import app
import gateway

def main():
 with tempfile.TemporaryDirectory() as tmp:
  os.environ['CAREERLINT_DB']=tmp+'/account.sqlite3'
  os.environ['CAREERLINT_PUBLIC']='0'
  os.environ['CAREERLINT_MODE']='development'
  codes=[]
  gateway.send_code=lambda email,code: codes.append(code)
  with TestClient(app) as client, sync_playwright() as p:
   browser=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None,args=['--no-sandbox'])
   page=browser.new_page(); errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
   def route(r):
    req=r.request
    headers={k:v for k,v in req.headers.items() if k not in ('host','content-length')}
    res=client.request(req.method,req.url,headers=headers,content=req.post_data_buffer)
    r.fulfill(status=res.status_code,headers=dict(res.headers),body=res.content)
   page.route('http://localhost:8000/**',route)
   page.goto('http://localhost:8000/#account')
   page.locator('#register').wait_for();page.locator('#email').fill('test@example.com');page.locator('#password').fill('short');page.locator('#register').click();assert '10–128' in page.locator('#accountMessage').inner_text()
   page.locator('#password').fill('long-password-123');page.locator('#register').click();page.wait_for_function("document.querySelector('#accountMessage').textContent.includes('Account created')")
   page.locator('#resend').click();page.wait_for_function("document.querySelector('#accountMessage').textContent.includes('new code')")
   page.locator('#verifyCode').fill(codes[-1]);page.locator('#verify').click();page.wait_for_function("document.querySelector('#accountMessage').textContent.includes('Email verified')")
   assert page.locator('#email').input_value()=='test@example.com'
   page.locator('#password').fill('wrong-password-123');page.locator('#login').click();page.wait_for_function("document.querySelector('#accountMessage').textContent.includes('Invalid credentials')")
   page.locator('#password').fill('long-password-123');page.locator('#login').click();page.locator('#logout').wait_for();assert 'test@example.com' in page.locator('#view').inner_text();assert 'Signed in successfully' in page.locator('#accountMessage').inner_text()
   page.reload();page.locator('#logout').wait_for();page.locator('#logout').click();page.locator('#login').wait_for();assert not errors,errors
   browser.close();print('Browser account registration, resend, verification, login, reload, logout and validation passed')
if __name__=='__main__': main()
