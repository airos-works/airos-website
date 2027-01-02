#!/usr/bin/env python3
"""Validate generated routes, assets, download coverage and complete archive."""
from html.parser import HTMLParser
import json
import re
import os
from pathlib import Path
from urllib.parse import unquote,urlsplit

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'dist'
BASE=os.getenv('BASE_PATH','').rstrip('/')
errors=[]
class Page(HTMLParser):
    def __init__(self):
        super().__init__();self.links=set();self.ids=set();self.h1=0
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if tag=='h1':self.h1+=1
        if 'id' in a:self.ids.add(a['id'])
        for key in ['href','src']:
            if key in a:self.links.add(a[key])
        if tag=='img' and 'alt' not in a:errors.append('Missing image alt text')
pages={}
for path in OUT.rglob('*.html'):
    p=Page();p.feed(path.read_text());pages[path]=p
    if p.h1!=1:errors.append(f'{path}: {p.h1} h1 headings')
for path,p in pages.items():
    for href in p.links:
        u=urlsplit(href)
        if u.scheme or u.netloc:continue
        target=unquote(u.path)
        if target.startswith('/'):
            if BASE and not target.startswith(BASE+'/'):errors.append(f'Wrong base path: {href}')
            target=target[len(BASE):].lstrip('/')
            dest=OUT/target
        else:dest=path.parent/target if target else path
        if dest.is_dir():dest=dest/'index.html'
        if not dest.exists():errors.append(f'{path}: broken link {href}')
        elif u.fragment and dest in pages and u.fragment not in pages[dest].ids:errors.append(f'{path}: missing anchor {href}')
for route in ['', 'apps', 'apps/aircal', 'apps/cloud-storage', 'privacy', 'hardware','docs','docs/kits','docs/neural','docs/neural/reference','docs/neural/examples','docs/install','docs/virtualization','downloads','downloads/write','report','source','changelog']:
    if not (OUT/route/'index.html').is_file():errors.append('Missing route '+route)
# The Summit page moved to Summit's own website; the old route redirects there.
if 'url=https://summitbrowser.works/' not in (OUT/'summit/index.html').read_text():errors.append('summit/ must redirect to summitbrowser.works')
# Google's app registrations need the privacy policy linked from each app's home page; every page's footer has it.
for path,p in pages.items():
    # summit/ and screenshots/ only redirect.
    if path.parent.name not in ('summit','screenshots') and BASE+'/privacy/' not in p.links:errors.append(f'{path}: no privacy policy link')
snapshot=json.loads((ROOT/'data/github.json').read_text())
changes=json.loads((OUT/'changes.json').read_text())
expected={(s['repo'],c['sha']) for s in snapshot['sources'] for c in s['commits']}
if {(c['repo'],c['sha']) for c in changes}!=expected:errors.append('Changelog lost Git history')
for c in changes:
    month=OUT/'changelog'/c['date'][:7]/'index.html'
    if month not in pages or c['url'] not in pages[month].links:errors.append('Missing monthly archive entry '+c['sha'])
for app in json.loads((ROOT/'content/project.json').read_text())['apps']:
    if app['repo'].lower() not in pages[OUT/'downloads/index.html'].ids:errors.append('Missing app '+app['name'])
for im in snapshot['images']:
    if im['assets']:
        names={a['name'] for a in im['assets']}
        image=next((n for n in names if n.endswith(('.iso.xz','.img.xz'))),None)
        if not image or image+'.sha256' not in names or 'manifest.json' not in names:errors.append('Incomplete image release '+im['target'])
report=pages.get(OUT/'report/index.html')
if report:
    forms=[l for l in report.links if '/issues/new?' in l]
    if len(forms)<10 or any(not re.match(r'https://github\.com/airos-works/[A-Za-z0-9_.-]+/issues/new\?template=airos-issue\.yml(&|$)',l) for l in forms):errors.append('Report page: every option must open an airOS issue form')
hidden=re.compile(json.loads((ROOT/'content/project.json').read_text())['hidden_subjects']['pattern'],re.I)
for path in OUT.rglob('*'):
    if path.suffix in ('.html','.json','.xml','.txt','.js','.css') and hidden.search(path.read_text()):errors.append(f'{path}: names a retired project')
if errors:raise SystemExit('\n'.join(errors))
print(f"OK: {len(pages)} HTML files, every internal link, {len(snapshot['apps'])} app entries, {len(changes)} archived commits")
