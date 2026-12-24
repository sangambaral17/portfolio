"""Optional real-browser smoke tests. Run: pip install playwright; playwright install chromium; python scripts/browser-check.py."""
from pathlib import Path
import os
import json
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
            for path in ['/', '/professional/', '/personal/'] + ['/projects/' + x.name for x in sorted((ROOT / 'projects').glob('*.html'))]:
                page.goto(base + path, wait_until='domcontentloaded')
                page.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode()}))")
                assert page.locator('h1').count() == 1, (width,path)
                assert page.locator('.brand-symbol img[src="/assets/urjaos-symbol.svg"]').count() == 1
                assert page.locator('.brand-symbol img').evaluate('(img) => img.complete && img.naturalWidth > 0')
                assert page.evaluate('document.documentElement.scrollWidth <= innerWidth + 1'), (width,path,'horizontal overflow')
                assert not errors, errors
                if width <= 900:
                    menu = page.locator('.menu-toggle')
                    menu.click()
                    assert menu.get_attribute('aria-expanded') == 'true'
                    page.keyboard.press('Escape')
                    assert menu.get_attribute('aria-expanded') == 'false'
                if path in ('/', '/professional/'):
                    portrait = page.locator('img[src="/assets/fluid-portrait.webp"]')
                    assert portrait.count() == 1
                    assert portrait.evaluate('(img) => img.naturalWidth === 1080 && img.naturalHeight === 1440')
                if path == '/':
                    assert page.locator('.fluid-focus-card').count() == 3
                    assert page.locator('.fluid-universe-logo[src="/assets/urjaos-wordmark.svg"]').count() == 1
                    # Native anchor navigation must settle below the sticky header.
                    page.locator('.fluid-page-nav a[href="#focus"]').click()
                    page.wait_for_function("location.hash === '#focus' && Math.abs(document.querySelector('#focus').getBoundingClientRect().top - parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop)) < 5")
                    # A native wheel action remains responsive without a custom scroll engine.
                    page.wait_for_timeout(450)  # allow native smooth anchor easing to finish
                    page.mouse.move(width // 2, height // 2)  # wheel over the page, not the sticky header
                    before = page.evaluate("scrollY")
                    page.mouse.wheel(0, 360)
                    page.wait_for_function("y => scrollY > y + 80", arg=before)
                    # Successive wheel inputs must respond immediately in both directions.
                    for dy in (240, 240, -240, -240):
                        y = page.evaluate("scrollY")
                        page.mouse.wheel(0, dy)
                        page.wait_for_function("([y,dy]) => dy > 0 ? scrollY > y + 60 : scrollY < y - 60", arg=[y,dy], timeout=5000)
                        page.wait_for_timeout(100)
                    page.locator('.footer-bottom a[href="#top"]').click()
                    page.wait_for_function("scrollY < 5")
                    assert page.evaluate("getComputedStyle(document.documentElement).scrollBehavior") == 'smooth'
                    page.emulate_media(reduced_motion='reduce')
                    page.wait_for_function("document.documentElement.dataset.motion === 'minimal'")
                    assert page.evaluate("getComputedStyle(document.documentElement).scrollBehavior") == 'auto'
                    assert not page.locator('.fluid-scroll-progress').is_visible()
                    page.emulate_media(reduced_motion='no-preference')
                    page.wait_for_function("document.documentElement.dataset.motion === 'calm'")
                    page.locator('[data-fluid-filter="energy"]').click()
                    assert page.locator('[data-fluid-project]:visible').count() == 2
                    page.locator('[data-fluid-filter="all"]').click()
                    assert page.locator('[data-fluid-project]:visible').count() == 6
                    page.locator('[data-ecosystem="data"]').click()
                    assert page.locator('#ecosystem-name').inner_text() == 'AllData'
                    page.locator('[data-stage="report"]').click()
                    assert 'Communicate' in page.locator('#stage-title').inner_text()
                    page.keyboard.press('Control+k')
                    assert page.locator('#fluid-search').is_visible()
                    page.locator('#fluid-search-input').fill('gaming')
                    assert page.locator('.fluid-search-results li').count() == 1
                    page.keyboard.press('Escape')
                    page.locator('#fluid-search').wait_for(state='hidden', timeout=3000)
                    page.emulate_media(reduced_motion='reduce')
                    page.wait_for_function("document.documentElement.dataset.motion === 'minimal'")
                    page.emulate_media(reduced_motion='no-preference')
                if path.startswith('/projects/'):
                    page.locator('.fluid-reading').click()
                    assert page.locator('body').get_attribute('data-reading') == 'true'
                    page.locator('.fluid-reading').click()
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
                page.goto(base + path, wait_until='networkidle')
                page.evaluate("Promise.all([...document.images].map(i=>{i.loading='eager';return i.decode()}))")
                output = ROOT / 'reports' / 'visual'
                output.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(output / (str(width) + '-' + (path.strip('/').replace('/', '-').replace('.html','') or 'home') + '.png')), animations='disabled')
                if width in (390, 1440) and path in ('/', '/professional/', '/personal/'):
                    page.screenshot(path=str(output / (str(width) + '-full-' + (path.strip('/') or 'home') + '.png')), full_page=True, animations='disabled')
            page.close()
            print(f'PASS: {width}px — all eleven routes, image decoding, navigation, no JS errors or horizontal overflow.')
        browser.close()
finally:
    server.shutdown()
    server.server_close()
