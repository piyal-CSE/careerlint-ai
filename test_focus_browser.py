"""Optional Chromium regression test: python test_focus_browser.py (requires playwright)."""
import os, subprocess, sys, time, urllib.request
from playwright.sync_api import sync_playwright

def main():
    server = subprocess.Popen([sys.executable, '-m', 'uvicorn', 'app:app', '--host', '127.0.0.1', '--port', '8765'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try:
                urllib.request.urlopen('http://127.0.0.1:8765', timeout=1).close(); break
            except OSError: time.sleep(.1)
        else: raise RuntimeError('Server did not start')
        with sync_playwright() as p:
            browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or None, args=['--no-sandbox'])
            for width in (1440, 1024, 768, 390):
                page = browser.new_page(viewport={'width':width,'height':900})
                page.goto('http://127.0.0.1:8765/#studio')
                page.locator('#resume').fill('Alex Morgan\n\nEXPERIENCE\n- Built Python APIs')
                page.locator('#focusMode').click()
                assert page.locator('aside').is_hidden()
                assert page.locator('main').bounding_box()['width'] >= width-2
                assert page.locator('#focusMode').get_attribute('aria-pressed') == 'true'
                assert page.locator('#preview').is_visible()
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1')
                page.locator('#version').click()
                assert page.locator('#focusMode').inner_text() == 'Exit focus mode'
                page.keyboard.press('Escape')
                assert page.locator('aside').is_visible()
                assert page.locator('#resume').input_value().startswith('Alex Morgan')
                page.locator('#focusMode').click()
                page.locator('#theme').click()
                assert page.locator('#focusMode').get_attribute('aria-pressed') == 'true'
                page.locator('#search').click()
                page.locator('#palette [data-page="analysis"]').click()
                page.wait_for_url('**/#analysis')
                assert page.locator('aside').is_visible()
                assert not page.locator('body').evaluate("e=>e.classList.contains('focus-mode')")
                page.close()
                print(f'{width}px: focus layout, rerender, escape, theme and navigation passed')
            browser.close()
    finally:
        server.terminate(); server.wait(timeout=10)
if __name__ == '__main__': main()
