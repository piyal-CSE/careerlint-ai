"""Capture real screenshots using a running local demo and Playwright Chromium.
Install: python -m pip install playwright; python -m playwright install chromium
Start CareerLint separately, then run this script. Uses an isolated browser context.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright

OUT = Path(__file__).parent / 'docs' / 'screenshots'
BASE = 'http://127.0.0.1:8000'

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page(viewport={'width':1440,'height':900}, color_scheme='light', reduced_motion='reduce')
        page.goto(BASE+'/landing.html')
        page.locator('h1').wait_for()
        page.screenshot(path=OUT/'landing.png', full_page=True)
        page.locator('[data-template=modern]').click()
        assert page.locator('#templateTitle').inner_text() == 'Modern'
        page.locator('#themeToggle').click()
        assert page.locator('html').get_attribute('data-theme') == 'dark'
        page.set_viewport_size({'width':390,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
        page.screenshot(path=OUT/'landing-mobile.png', full_page=True)
        page.set_viewport_size({'width':1440,'height':900})
        page.goto(BASE+'/index.html#overview')
        page.locator('#demo').click()
        page.locator('#analyse').click()
        page.wait_for_function("document.querySelector('#err')?.textContent === 'Analysis complete'")
        page.screenshot(path=OUT/'ats-analysis.png', full_page=True)
        for route, name in [('overview','dashboard'),('studio','resume-studio'),('templates','templates'),('tracker','application-tracker'),('account','ai-settings')]:
            page.goto(BASE+'/index.html#'+route)
            page.wait_for_timeout(500)
            page.screenshot(path=OUT/(name+'.png'), full_page=True)
        browser.close()
    print('Screenshots saved in', OUT)
if __name__ == '__main__':
    main()
