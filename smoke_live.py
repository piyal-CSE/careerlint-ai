"""Non-destructive smoke check with synthetic data in fresh browser contexts.
Run: python smoke_live.py [https://your-service.onrender.com]
Requires Playwright Chromium. No real CVs, accounts or API keys are used.
"""
import sys
from playwright.sync_api import sync_playwright
BASE=(sys.argv[1] if len(sys.argv)>1 else 'https://careerlint-ai.onrender.com').rstrip('/')
CV='Alex Morgan\nEmail: alex@example.com\n\nSUMMARY\nSoftware engineer\n\nSKILLS\nPython, FastAPI, SQL\n\nEXPERIENCE\nBuilt REST APIs.'

def main():
    with sync_playwright() as p:
        browser=p.chromium.launch()
        page=browser.new_page(viewport={'width':1440,'height':900},accept_downloads=True)
        page.set_default_timeout(30000)
        assert page.goto(BASE+'/',timeout=120000).ok
        assert page.locator('h1').is_visible()
        assert page.request.get(BASE+'/healthz').json()['status']=='ok'
        a=page.request.get(BASE+'/api/account').json()
        assert a['mode']=='hosted' and not any(a[k] for k in ('auth_available','shared_available','local_available'))
        assert len(page.request.get(BASE+'/api/templates').json())==12
        page.locator('[data-template=modern]').click()
        assert page.locator('#templateTitle').inner_text()=='Modern'
        page.locator('#themeToggle').click()
        print('PASS: hosted homepage, health, templates, theme and account restrictions')
        page.goto(BASE+'/index.html#overview')
        page.locator('#demo').click()
        page.locator('#analyse').click()
        page.wait_for_function("document.querySelector('#err')?.textContent === 'Analysis complete'")
        assert page.locator('#results').is_visible()
        page.goto(BASE+'/index.html#studio')
        page.locator('#resume').fill(CV)
        page.locator('#template').select_option('modern')
        page.locator('#focusMode').click()
        assert page.locator('aside').is_hidden() and page.locator('#preview').is_visible()
        page.keyboard.press('Escape')
        assert page.locator('aside').is_visible()
        print('PASS: analysis, resume editing, template selection and focus mode')
        for fmt in ('pdf','docx','txt'):
            resp=page.request.post(BASE+'/api/export/'+fmt,data={'resume':CV,'template':'modern'},headers={'Origin':BASE})
            assert resp.ok, (fmt,resp.status)
            assert resp.body(), fmt
        print('PASS: PDF, DOCX and TXT export endpoints')
        # New context avoids desktop preferences. Only ordinary UI requests are made.
        mobile=browser.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
        mobile.goto(BASE+'/',timeout=120000)
        for route in ('','/index.html#overview','/index.html#studio','/index.html#analysis','/index.html#templates','/index.html#tracker'):
            if route: mobile.goto(BASE+route)
            mobile.wait_for_timeout(250)
            assert mobile.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), 'Horizontal overflow: '+route
            print('PASS: mobile width',route or '/')
        browser.close()
    print('Smoke checks completed. Live AI generation and document import still require manual testing.')
if __name__=='__main__': main()
