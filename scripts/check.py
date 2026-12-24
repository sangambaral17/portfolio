"""Check the generated visitor journey, links, metadata and content boundaries."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import json
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
errors = []


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__(convert_charrefs=True)
        self.path = path
        self.ids = set()
        self.refs = []
        self.h1 = 0
        self.canonical = False
        self.description = False
        self.title = False
        self.og = False
        self.active_routes = []

    def handle_starttag(self, tag, attributes):
        attrs = dict(attributes)
        if 'id' in attrs:
            if attrs['id'] in self.ids:
                errors.append(f'{self.path}: duplicate ID {attrs["id"]}')
            self.ids.add(attrs['id'])
        self.h1 += tag == 'h1'
        self.title = self.title or tag == 'title'
        if tag == 'meta':
            self.description = self.description or (attrs.get('name') == 'description' and bool(attrs.get('content')))
            self.og = self.og or attrs.get('property') == 'og:image'
            if attrs.get('property') == 'og:image':
                self.refs.append(attrs.get('content', '').removeprefix('https://sangambaral.com.np'))
        if tag == 'link' and attrs.get('rel') == 'canonical':
            self.canonical = attrs.get('href', '').startswith('https://sangambaral.com.np/')
        if tag == 'img':
            if ('alt' not in attrs or (not attrs['alt'] and attrs.get('aria-hidden') != 'true') or not attrs.get('width') or not attrs.get('height')):
                errors.append(f'{self.path}: image lacks alternative text or dimensions')
        if tag == 'a' and attrs.get('target') == '_blank':
            if 'noopener' not in attrs.get('rel', ''):
                errors.append(f'{self.path}: external window lacks noopener')
        if tag == 'a' and 'route-link' in attrs.get('class', '') and attrs.get('aria-current') == 'page':
            self.active_routes.append(attrs.get('href'))
        for attr in ('src', 'href'):
            if attrs.get(attr):
                self.refs.append(attrs[attr])


catalog = json.loads((ROOT / 'content/projects.json').read_text(encoding='utf-8'))
projects = catalog['projects']
assert len(projects) == 7, 'Expected seven curated projects'
assert len({p['id'] for p in projects}) == len(projects), 'Duplicate project IDs'
assert sum(p['featured'] for p in projects) == 4, 'Expected four featured projects'
for project in projects:
    if project['sourceVisibility'] == 'private':
        assert not project['sourceUrl'] and not project['demoUrl'], 'Private project has an unreviewed public destination'
assert (ROOT / 'CNAME').read_text().strip() == 'sangambaral.com.np', 'Custom domain changed'

paths = [ROOT / 'index.html', ROOT / 'professional/index.html', ROOT / 'personal/index.html'] + sorted((ROOT / 'projects').glob('*.html'))
assert len(paths) == 11, 'Expected three identity routes, seven stories and legacy EMBER alias'
pages = {}
for path in paths:
    source = path.read_text(encoding='utf-8')
    page = Page(path.relative_to(ROOT))
    page.feed(source)
    pages[path.resolve()] = page
    if page.h1 != 1 or not all([page.title, page.description, page.canonical, page.og]):
        errors.append(f'{page.path}: incomplete headings or discovery metadata')
    expected_route = '/' if path == ROOT / 'index.html' else '/personal/' if path == ROOT / 'personal/index.html' else '/professional/'
    if page.active_routes != [expected_route]:
        errors.append(f'{page.path}: wrong current navigation route')
    if path.parent.name == 'projects' and 'href="/professional/#work"' not in source:
        errors.append(f'{page.path}: project backlink does not lead to professional work')
    if '@@' in source or 'pre-entry' in source or 'cdn.jsdelivr.net/three' in source:
        errors.append(f'{page.path}: unresolved template or legacy entry gate')
    for ld in re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S):
        json.loads(ld)

local_refs = 0
for path, page in pages.items():
    for ref in page.refs:
        parsed = urlsplit(ref)
        if parsed.scheme or parsed.netloc:
            continue
        target = (ROOT / unquote(parsed.path.lstrip('/'))) if parsed.path.startswith('/') else (path.parent / unquote(parsed.path))
        if not parsed.path:
            target = path
        if target.is_dir():
            target = target / 'index.html'
        target = target.resolve()
        local_refs += 1
        if not target.is_relative_to(ROOT):
            errors.append(f'{page.path}: link escapes website root: {ref}')
        elif not target.exists():
            errors.append(f'{page.path}: missing local target: {ref}')
        elif parsed.fragment and target in pages and parsed.fragment not in pages[target].ids:
            errors.append(f'{page.path}: missing fragment: {ref}')

for svg in (ROOT / 'assets').glob('*.svg'):
    ET.parse(svg)
sitemap = ET.parse(ROOT / 'sitemap.xml')
published = {item.text for item in sitemap.findall('.//{http://www.sitemaps.org/schemas/sitemap/0.9}loc')}
assert published == {'https://sangambaral.com.np/', 'https://sangambaral.com.np/professional/', 'https://sangambaral.com.np/personal/', 'https://sangambaral.com.np/projects/powerveyra.html', 'https://sangambaral.com.np/projects/ember.html', 'https://sangambaral.com.np/projects/nepalkhata.html', 'https://sangambaral.com.np/projects/abroadmitra.html'}, 'Sitemap must promote only the main routes and selected case studies'
for path in (ROOT / 'index.html', ROOT / 'professional/index.html'):
    html = path.read_text(encoding='utf-8')
    for url in ('https://urjaos.com/', 'https://janata.urjaos.com/', 'https://stock.urjaos.com/', 'https://urjaos.com/atlas/', 'https://urjaos.com/electricity/', 'https://urjaos.com/solar/', 'https://urjaos.com/hydro/', 'https://urjaos.com/calculator/', 'https://urjaos.com/arena/3d/'):
        assert url in html, f'Missing verified destination: {url}'
    assert 'DocuMind' not in html and 'In development' in html
    assert 'assets/urjaos-wordmark.svg' in html
    assert 'https://alldata.urjaos.com/' in html
for project in projects:
    if project['id'] not in {'powerveyra', 'ember', 'abroadmitra', 'nepalkhata'}:
        archived = ROOT / 'projects' / f'{project["id"]}.html'
        assert 'content="noindex, follow"' in archived.read_text(encoding='utf-8')
        assert f'https://sangambaral.com.np/projects/{project["id"]}.html' not in published
assert 'href="/projects/abroadmitra.html"' in (ROOT / 'projects/ember.html').read_text(encoding='utf-8')
legacy = (ROOT / 'projects/walsong-fit.html').read_text()
assert 'href="https://sangambaral.com.np/projects/ember.html"' in legacy and 'content="noindex, follow"' in legacy
for path in (ROOT / 'index.html', ROOT / 'professional/index.html'):
    source = path.read_text()
    assert 'EMBER Athletic Club' in source and 'Walsong Fit' not in source
    assert 'https://ember.urjaos.com/' in source
    assert 'https://github.com/sangambaral17/JanataOS' in source
    assert 'https://github.com/sangambaral17/NepalKhata' in source
    assert 'https://github.com/sangambaral17/AbroadMitra' in source
    for private_repo in ('EMBER', 'SolarScope', 'HydroScope', 'PowerVeyra'):
        assert f'https://github.com/sangambaral17/{private_repo}' not in source
assert (ROOT / 'assets/social-card.png').read_bytes()[:8] == b'\x89PNG\r\n\x1a\n', 'Missing PNG social card'
if errors:
    raise SystemExit('\n'.join(errors))
print(f'PASS: {len(paths)} pages, {local_refs} local references, 7 curated stories, image/SVG metadata and private-project link boundaries.')

# Consulting remains an ongoing practice, not a dated role.
profile = json.loads((ROOT / 'content/profile.json').read_text(encoding='utf-8'))
assert 'period' not in profile['independentPractice']
assert all(item['role'] != 'Independent Software Consultant' for item in profile['experience'])
professional = (ROOT / 'professional/index.html').read_text(encoding='utf-8')
assert 'id="consulting"' in professional and 'Independent practice / Ongoing' in professional
assert 'Sep 2025 — Mar 2026' not in professional
assert professional.count('class="career-role"') == len(profile['experience'])
print('PASS: independent consulting is separate from the employment chronology.')

# Release gates: static accessibility, image dimensions, resource budgets and safe links.
from struct import unpack
for file in paths:
    source = file.read_text(encoding='utf-8')
    assert '<html lang="en">' in source and '<main id="main">' in source
    assert 'class="skip-link" href="#main"' in source
    assert 'aria-controls="site-navigation"' in source and 'id="site-navigation"' in source
    assert not re.search(r'(?:href|src)="(?:javascript:|http://)', source, re.I)
    assert not re.search(r'\son(?:click|load|error)\s*=', source, re.I)
    for script in re.findall(r'<script\b[^>]*>', source):
        assert 'application/ld+json' in script or 'src="/assets/' in script
    assert len(source.encode('utf-8')) <= 80_000, f'HTML size budget exceeded: {file}'
for name in ('social-card.png', 'professional-social.png', 'personal-social.png'):
    data = (ROOT / 'assets' / name).read_bytes()
    assert data[:8] == b'\x89PNG\r\n\x1a\n' and unpack('>II', data[16:24]) == (1200,630)
for asset in (ROOT / 'assets').iterdir():
    if asset.is_file():
        assert asset.stat().st_size <= 350_000, f'Asset budget exceeded: {asset}'
for file in (ROOT / 'index.html', ROOT / 'professional/index.html'):
    source = file.read_text(encoding='utf-8')
    assert 'https://janata.urjaos.com/kirtipur/' in source
    assert 'https://stock.urjaos.com/#trust' in source
print('PASS: static accessibility landmarks, safe links, social card dimensions and asset budgets.')

# Personal worlds: all four sections and progressively enhanced play controls.
personal = (ROOT / 'personal/index.html').read_text(encoding='utf-8')
for name in ('travel', 'gaming', 'ai', 'film'):
    assert f'id="{name}"' in personal and f'data-life-next="{name}"' in personal
    if (ROOT / f'assets/personal-{name}.webp').is_file():
        assert f'/assets/personal-{name}.webp' in personal
assert personal.count('class="life-card ') == 4
assert 'AI-created or illustrative' in personal
print('PASS: four personal worlds, image availability and interactive controls.')

assert 'id="discovery-pick"' in personal and 'id="discovery-result"' in personal
assert 'Life Outside the Code' in personal
print('PASS: discovery deck controls and synchronized personal-page title.')


# Portrait-led identity: image availability, metadata, and professional print action.
portrait = ROOT / 'assets/sangam-baral.webp'
assert portrait.read_bytes()[:4] == b'RIFF' and portrait.read_bytes()[8:12] == b'WEBP'
for route in (ROOT / 'index.html', ROOT / 'professional/index.html'):
    source = route.read_text(encoding='utf-8')
    assert 'src="/assets/fluid-portrait.webp"' in source
    assert 'href="/assets/fluid-portrait.webp" fetchpriority="high"' in source
    assert '"image": "https://sangambaral.com.np/assets/sangam-baral.webp"' in source
assert 'class="fluid-focus-grid"' in (ROOT / 'index.html').read_text(encoding='utf-8')
assert 'print-profile' in professional and 'window.print()' in (ROOT / 'assets/main.js').read_text(encoding='utf-8')
print('PASS: portrait, portrait preload, structured identity metadata, focus links and print action.')

# Verify exact upstream Git blob identities, not hand-drawn substitutes.
import hashlib
def blob_sha(path):
    data = path.read_bytes()
    return hashlib.sha1(b"blob " + str(len(data)).encode() + b"\0" + data).hexdigest()
assert blob_sha(ROOT / 'assets/urjaos-symbol.svg') == 'b7c622e2b925056cbe8453bbe410deb794e14e02'
assert blob_sha(ROOT / 'assets/urjaos-wordmark.svg') == '33bfd92f94e0f400bfb6ccb7c695f22ae8c4ae1f'
assert (ROOT / 'assets/favicon.svg').read_bytes() == (ROOT / 'assets/urjaos-symbol.svg').read_bytes()
print("PASS: canonical UrjaOS symbol, wordmark and favicon.")
