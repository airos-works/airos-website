#!/usr/bin/env python3
"""Snapshot public GitHub sources. No truncation, invented assets, or runtime API dependency."""
import concurrent.futures
import datetime
import json
import os
from pathlib import Path
import re
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / 'content/project.json').read_text())
OWNER = CONFIG['owner']
CACHE = ROOT / '.cache'
CACHE.mkdir(exist_ok=True)
TOKEN = os.environ.get('GH_TOKEN') or os.environ.get('GITHUB_TOKEN')
if not TOKEN:
    TOKEN = subprocess.check_output(['gh', 'auth', 'token'], text=True).strip()

def api(path, missing=False):
    request = urllib.request.Request('https://api.github.com/' + path, headers={
        'Authorization': 'Bearer ' + TOKEN, 'Accept': 'application/vnd.github+json',
        'X-GitHub-Api-Version': '2022-11-28', 'User-Agent': 'airos-website'})
    for attempt in range(4):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return json.load(response)
        except urllib.error.HTTPError as error:
            if error.code == 404 and missing:
                return None
            if error.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(2 ** attempt)

def contents(repo, path, ref):
    import base64
    result = api(f'repos/{repo}/contents/{path}?ref={ref}')
    return json.loads(base64.b64decode(result['content']))

def quote(value):
    return urllib.parse.quote(value, safe='')

def peel(repo, base):
    # A pinned base may be an annotated tag object (moby, containerd). Git peels it
    # to its commit; the compare API does not, and answers 404.
    while re.fullmatch(r'[0-9a-f]{40}', base) and (tag := api(f'repos/{repo}/git/tags/{base}', missing=True)):
        base = tag['object']['sha']
    return base

def collect(source):
    repo, branch = source['repo'], source['branch']
    if api(f'repos/{repo}')['private']:
        raise RuntimeError('Refusing to export private Git history: ' + repo)
    ref = branch
    branch_info = api(f'repos/{repo}/branches/{quote(branch)}', missing=bool(source.get('pinned')))
    if branch_info is None:
        # The lock can outlive a feature branch. Verify its commit is still public.
        ref = source['pinned']
        head = api(f'repos/{repo}/commits/{quote(ref)}')['sha']
        print(f'{repo}@{branch}: branch missing, using pinned commit {head}', flush=True)
    else:
        head = branch_info['commit']['sha']
    base = source.get('base')
    key = repo.replace('/', '_') + '_' + quote(branch) + '.json'
    cache_path = CACHE / key
    previous = json.loads(cache_path.read_text()) if cache_path.exists() else {}
    if previous.get('head') == head and previous.get('base') == base and previous.get('authors'):
        records = previous['commits']
    else:
        records = []
        page = 1
        expected = None
        compare_base = base and peel(repo, base)
        while True:
            if base:
                response = api(f'repos/{repo}/compare/{quote(compare_base)}...{head}?per_page=100&page={page}')
                expected = response['total_commits']
                commits = response['commits']
            else:
                commits = api(f'repos/{repo}/commits?sha={head}&per_page=100&page={page}')
            for c in commits:
                records.append({'sha': c['sha'], 'url': c['html_url'],
                    'date': c['commit']['committer']['date'],
                    'subject': c['commit']['message'].splitlines()[0],
                    'author': (c.get('author') or {}).get('login'),
                    'email': c['commit']['author']['email']})
            if (expected is not None and len(records) >= expected) or len(commits) < 100:
                break
            page += 1
        if expected is not None and len(records) != expected:
            raise RuntimeError(f'Incomplete Git history for {repo}: {len(records)}/{expected}')
        if len({c['sha'] for c in records}) != len(records):
            raise RuntimeError(f'Duplicate Git history pages for {repo}')
        cache_path.write_text(json.dumps({'head': head, 'base': base, 'authors': True, 'commits': records}))
    # The changelog covers the owner's own work on each fork, not the upstream or
    # imported history it builds on (content/project.json).
    total = len(records)
    owner = CONFIG['changelog_authors']
    records = [{k: c[k] for k in ('sha', 'url', 'date', 'subject')} for c in records
               if c['author'] in owner['logins'] or c['email'].lower() in owner['emails']]
    print(f"{repo}@{branch}: {len(records)} of {total} commits", flush=True)
    # Retired projects are not named on the site (content/project.json).
    hidden = re.compile(CONFIG['hidden_subjects']['pattern'], re.I)
    records = [c for c in records if not hidden.search(c['subject'])]
    return {**source, 'ref': ref, 'head': head, 'commits': records,
            'url': f'https://github.com/{repo}/tree/{quote(ref)}'}

def release(app):
    repo = f'{OWNER}/' + app['repo']
    metadata = api(f'repos/{repo}', missing=True)
    if metadata is None or metadata['private']:
        return {**app, 'release': None, 'assets': [], 'private': True}
    result = api(f'repos/{repo}/releases/tags/latest', missing=True)
    if result is None:
        return {**app, 'release': None, 'assets': []}
    return {**app, 'release': result['html_url'], 'published': result['published_at'],
            'assets': [{k: a.get(k) for k in ['name', 'size', 'browser_download_url', 'digest']}
                       for a in result['assets'] if a['name'].endswith('.hpkg') and a['state'] == 'uploaded']}

def main():
    ci_head = api(f'repos/{OWNER}/airos-ci/commits/main')['sha']
    manifest = contents(f'{OWNER}/airos-ci', 'forks/forks.json', ci_head)
    lock = contents(f'{OWNER}/airos-ci', 'forks/forks.lock.json', ci_head)
    sources = [dict(name='Haiku / airOS', repo=f'{OWNER}/haiku', branch='master',
                    base=CONFIG['haiku_base'], group='Operating system',
                    description='Haiku kernel, desktop, drivers and airOS integration.'),
               dict(name='Build pipelines', repo=f'{OWNER}/airos-ci', branch='main',
                    group='Build infrastructure', description='SDKs, packages, images and source provenance.')]
    for branch in ['rpi4']:
        sources.append(dict(name='Haiku / ' + branch, repo=f'{OWNER}/haiku', branch=branch,
                            base=CONFIG['haiku_base'], group='Operating system',
                            description='Active device or release branch; includes work awaiting integration into master.'))
    for app in CONFIG['apps'] + CONFIG['extra_repos']:
        repo = f'{OWNER}/' + app['repo']
        metadata = api(f'repos/{repo}', missing=True)
        if metadata is None or metadata['private']:
            print('Skipping nonpublic source: ' + repo, flush=True)
            continue
        entry = dict(name=app['name'], repo=repo, branch=app.get('branch', metadata['default_branch']),
                     description=app['description'], group='Applications')
        if app.get('upstream'):
            upstream = api(f"repos/{app['upstream']}")
            comparison = api(f"repos/{repo}/compare/{app['upstream'].split('/')[0]}:{upstream['default_branch']}...{entry['branch']}")
            entry['base'] = comparison['merge_base_commit']['sha']
            entry['group'] = 'Build infrastructure'
        sources.append(entry)
    for component in manifest['components']:
        pin = lock[component['name']]
        sources.append(dict(name=component['name'], repo=f'{OWNER}/' + pin['repo'],
                            branch=pin['branch'], base=CONFIG.get('history_bases', {}).get(component['name'], {}).get('base', pin.get('base_commit')),
                            group='Libraries & firmware', description=component['used_by'],
                            pinned=pin['commit'], upstream=pin.get('upstream')))
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        sources = list(pool.map(collect, sources))
        apps = list(pool.map(release, CONFIG['apps']))
    images = []
    releases = []
    page = 1
    while True:
        batch = api(f'repos/{OWNER}/haiku/releases?per_page=100&page={page}')
        releases.extend(batch)
        # Do not silently lose a target whose latest build is older than the
        # first page of other architectures' releases.
        if len(batch) < 100:
            break
        page += 1
    for target in ['x86_64', 'arm64', 'rpi4', 'cubie', 'apple']:
        candidates = [r for r in releases if not r['draft'] and r['tag_name'].startswith(f'image-{target}-')]
        result = max(candidates, key=lambda r: r['published_at']) if candidates else None
        images.append({'target': target, 'release': result['html_url'] if result else None,
                       'published': result['published_at'] if result else None,
                       'assets': [{k: a.get(k) for k in ['name', 'size', 'browser_download_url', 'digest']}
                                  for a in (result or {}).get('assets', []) if a['state'] == 'uploaded']})
    snapshot = dict(updated=datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),
                    ci_head=ci_head, sources=sources, apps=apps, images=images)
    # Commit the snapshot only after every source succeeds. A failed refresh must not
    # replace the previous complete site with a partial archive.
    destination = ROOT / 'data/github.json'
    temp = destination.with_suffix('.tmp')
    temp.write_text(json.dumps(snapshot, indent=2) + '\n')
    temp.replace(destination)
    print(f'Snapshot complete: {len(sources)} sources, {sum(len(s["commits"]) for s in sources)} commits')

if __name__ == '__main__':
    main()
