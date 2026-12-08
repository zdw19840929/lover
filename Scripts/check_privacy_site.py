#!/usr/bin/env python3
"""Check complete local website links, language editions, bundled parity and manifests."""
from html.parser import HTMLParser
import json
from pathlib import Path
import plistlib
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'PrivacySite' if (ROOT / 'PrivacySite').is_dir() else ROOT


class Page(HTMLParser):
    def __init__(self):
        super().__init__(); self.language = None; self.h1 = 0; self.links = []; self.ids = set(); self.scripts = 0; self.viewport = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == 'html': self.language = attrs.get('lang')
        if tag == 'h1': self.h1 += 1
        if tag == 'script': self.scripts += 1
        if tag == 'meta' and attrs.get('name') == 'viewport': self.viewport = True
        if 'id' in attrs: self.ids.add(attrs['id'])
        for key in ('href', 'src'):
            if key in attrs: self.links.append(attrs[key])


pages = {}
for path in (SITE / 'docs').rglob('*.html'):
    page = Page(); page.feed(path.read_text()); pages[path] = page
    assert page.language in ['en', 'ja', 'zh-Hans', 'zh-Hant'], path
    assert page.h1 == 1 and page.viewport, path
    assert page.scripts == (1 if path.parent.name == 'join' else 0), path
assert len(pages) == 21
links = 0
for path, page in pages.items():
    for link in page.links:
        url = urlsplit(link)
        if url.scheme in ['https', 'mailto']:
            continue
        assert not url.scheme and not url.netloc, (path, link)
        if url.path:
            assert url.path.startswith('/lover/'), (path, link)
            target = SITE / 'docs' / unquote(url.path.removeprefix('/lover/'))
            if target.is_dir(): target /= 'index.html'
        else:
            target = path
        assert target.is_file(), (path, link)
        if url.fragment:
            assert url.fragment in pages[target].ids, (path, link)
        links += 1

for code in ['en', 'ja', 'zh-Hans', 'zh-Hant']:
    source = SITE / 'content' / f'{code}.json'
    content = json.loads(source.read_text())
    assert content['operator'] == 'DAWEI' and content['email'] == 'dw19840929@foxmail.com'
    assert len(content['documents']) == 3
    if (ROOT / 'App').is_dir():
        assert (ROOT / 'App/Resources/Legal' / f'legal-{code}.json').read_bytes() == source.read_bytes()

if (ROOT / 'App').is_dir():
    for target in ['App', 'Widget']:
        manifest = plistlib.loads((ROOT / target / 'PrivacyInfo.xcprivacy').read_bytes())
        assert manifest['NSPrivacyTracking'] is False
        apis = {x['NSPrivacyAccessedAPIType']: x['NSPrivacyAccessedAPITypeReasons'] for x in manifest['NSPrivacyAccessedAPITypes']}
        assert apis['NSPrivacyAccessedAPICategoryUserDefaults'] == ['CA92.1', '1C8F.1']
        assert apis['NSPrivacyAccessedAPICategoryFileTimestamp'] == ['C617.1']
        assert ('NSPrivacyAccessedAPICategorySystemBootTime' in apis) == (target == 'App')
print(json.dumps({'pages': len(pages), 'valid_internal_links': links, 'languages': 4, 'offline_parity': 'passed', 'manifests': 'passed' if (ROOT / 'App').is_dir() else 'not applicable'}))
