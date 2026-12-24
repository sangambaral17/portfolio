"""Optional real-browser smoke tests. Run: pip install playwright; playwright install chromium; python scripts/browser-check.py."""
from pathlib import Path
import os
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=str(ROOT)))
Thread(target=server.serve_forever, daemon=True).start()
base = f'http://127.0.0.1:{server.server_port}'
try:
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=os.environ.get('CHROMIUM_EXECUTABLE') or None)
        for width, height in [(320,740),(390,844),(768,1024),(1440,900)]:
            page = browser.new_page(viewport={'width':width,'height':height})
            errors = []
            page.on('pageerror', lambda error: errors.append(str(error)))
            # Test deterministically without third-party fonts or external sites.
            page.route('https://**/*', lambda route: route.abort())
            for path in ['/', '/professional/', '/personal/', '/projects/powerveyra.html', '/projects/walsong-fit.html']:
                page.goto(base + path, wait_until='domcontentloaded')
                page.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode()}))")
                assert page.locator('h1').count() == 1, (width,path)
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (width,path,'horizontal overflow')
                assert not errors, errors
                if width <= 600:
                    menu = page.locator('.menu-toggle')
                    menu.click()
                    assert menu.get_attribute('aria-expanded') == 'true'
                    page.keyboard.press('Escape')
                    assert menu.get_attribute('aria-expanded') == 'false'
                if path in ('/', '/professional/'):
                    portrait = page.locator('img[src="/assets/sangam-baral.webp"]')
                    assert portrait.count() == 1
                    assert portrait.evaluate('(img) => img.naturalWidth === 1080 && img.naturalHeight === 1440')
                if path == '/':
                    assert page.locator('.focus-card').count() == 3
                    # The legacy identity stylesheet must not constrain this hero.
                    assert page.locator('.founder-identity-description').evaluate("(el) => getComputedStyle(el).display === 'block'")
                    assert page.locator('.founder-identity-actions').evaluate("(el) => getComputedStyle(el).marginLeft === '0px'")
                    assert page.locator('.founder-identity-description').evaluate("(el) => el.getBoundingClientRect().width >= Math.min(300, el.parentElement.getBoundingClientRect().width) - 2")
                if path == '/professional/':
                    page.evaluate('window.print = () => { window.profilePrinted = true; }')
                    page.locator('.print-profile').click()
                    assert page.evaluate('window.profilePrinted === true')
                if path == '/personal/':
                    seen = set()
                    for _ in range(12):
                        page.locator('#discovery-pick').click()
                        seen.add(page.locator('#discovery-result').inner_text())
                    assert len(seen) == 12, (width, 'discovery repeated before deck exhausted')
                    target = page.locator('#discovery-open').get_attribute('href')
                    assert target in ('#travel', '#gaming', '#ai', '#film')
                    page.locator('#discovery-open').click()
                    assert page.locator(target + ' details').get_attribute('open') is not None
                    page.locator(target + ' summary').click()
                    for key in ('travel', 'gaming', 'ai', 'film'):
                        card = page.locator('#' + key)
                        card.locator('summary').click()
                        prompt = card.locator('.life-prompt')
                        before = prompt.inner_text()
                        card.locator('[data-life-next]').click()
                        assert prompt.inner_text() != before, (width,key,'idea did not change')
                        card.locator('summary').click()
                    assert not errors, errors
                if path == '/professional/':
                    assert page.locator('#consulting').count() == 1
                    assert page.locator('.career-role').count() == 4
            page.close()
            print(f'PASS: {width}px — five primary routes, image decoding, navigation, no JS errors or horizontal overflow.')
        browser.close()
finally:
    server.shutdown()
    server.server_close()
