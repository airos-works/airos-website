#!/usr/bin/env python3
"""Dependency-free static site builder; works at a custom domain or Pages subpath."""
from collections import defaultdict
from datetime import datetime
from html import escape as e
import json
import os
from pathlib import Path
import shutil
import sys
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'dist'
BASE = os.getenv('BASE_PATH', '').rstrip('/')
ORIGIN = os.getenv('SITE_URL', 'https://airos.works').rstrip('/')
D = json.loads((ROOT / 'data/github.json').read_text())
# GitHub organization that hosts every airOS repository (content/project.json).
GITHUB = 'https://github.com/' + json.loads((ROOT / 'content/project.json').read_text())['owner']
UPDATED = D['updated'][:10]
# Summit has its own website; the Summit links in the navigation and on the home and apps pages go there.
SUMMIT_SITE = 'https://summitbrowser.works'
NAV = [('', 'Project'), ('apps/', 'Apps'), (SUMMIT_SITE, 'Summit'), ('hardware/', 'New hardware'), ('docs/', 'Documentation'), ('downloads/', 'Downloads'), ('source/', 'Source code'), ('report/', 'Report an issue'), ('changelog/', 'Changelog')]
# Documentation's menu in the header: the API pages (docs/ and the pages under it
# but the guides), the installation guides and running air/OS in a virtual machine.
DOCS_MENU = [('docs/', 'API'), ('docs/install/', 'Installation'), ('docs/virtualization/', 'Virtualization')]
# The privacy policy, linked from every page's footer. Google's sign-in registrations for airCal and
# Cloud Storage name this address, so it must not move.
PRIVACY = ('privacy/', 'Privacy')
# The community subreddit, linked from the header (icon) and the footer.
REDDIT = 'https://reddit.com/r/air_os'
REDDIT_ICON = '<svg class="reddit-icon" viewBox="0 0 24 24" aria-hidden="true"><ellipse cx="12" cy="14.6" rx="8" ry="5.6"/><circle cx="4.9" cy="10.6" r="1.7"/><circle cx="19.1" cy="10.6" r="1.7"/><path d="M12 9l1.3-4.8 3.6.9"/><circle cx="18.4" cy="5.4" r="1.4"/><circle class="dot" cx="9.1" cy="13.6" r=".6"/><circle class="dot" cx="14.9" cy="13.6" r=".6"/><path d="M9.2 17.1c1.7 1.1 3.9 1.1 5.6 0"/></svg>'

def url(path=''):
    # Absolute URLs (an external site in NAV) pass through unchanged.
    return path if path.startswith('https://') else BASE + '/' + path

def link(href, label, cls=''):
    return f'<a href="{e(href, quote=True)}" class="{cls}">{label}</a>'

def page(path, title, description, body):
    canonical = ORIGIN + '/' + path
    current = lambda p: p == path or p in ('apps/', 'changelog/', 'downloads/', 'docs/') and path.startswith(p)
    def nav_item(p, t):
        if p != 'docs/':
            return link(url(p), t, 'active' if current(p) else '')
        # A menu that opens on hover or keyboard focus; the link itself still goes to docs/.
        section = next((q for q, _ in DOCS_MENU[1:] if path.startswith(q)), 'docs/')
        items = ''.join(link(url(q), label, 'active' if current(p) and q == section else '') for q, label in DOCS_MENU)
        label = t + ' <span class="caret" aria-hidden="true">▾</span>'
        return f'<div class="nav-menu">{link(url(p), label, "active" if current(p) else "")}<div class="nav-dropdown">{items}</div></div>'
    nav = ''.join(nav_item(p, t) for p, t in NAV if p != 'downloads/')
    cta = link(url('downloads/'), 'Downloads', 'button primary header-cta' + (' active' if current('downloads/') else ''))
    reddit = f'<a class="header-social" href="{REDDIT}" aria-label="air/OS on Reddit" title="r/air_os on Reddit">{REDDIT_ICON}</a>'
    footer_links = ''.join(f'<li>{link(url(p), t)}</li>' for p, t in NAV[:5] + DOCS_MENU[1:] + NAV[5:] + [PRIVACY])
    html = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>air/OS</title><meta name="description" content="{e(description, quote=True)}">
<link rel="canonical" href="{canonical}"><meta property="og:title" content="air/OS">
<meta property="og:description" content="{e(description, quote=True)}"><meta property="og:type" content="website">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{ORIGIN}/assets/logo.png">
<link rel="icon" href="{url('favicon.ico')}" sizes="16x16 32x32 48x48"><link rel="icon" type="image/svg+xml" href="{url('assets/favicon.svg')}" sizes="any"><link rel="stylesheet" href="{url('assets/site.css')}">
<script src="{url('assets/site.js')}" defer></script></head>
<body class="{'home' if path == '' else 'inner'}"><a class="skip" href="#main">Skip to content</a><header class="site-header"><div class="wrap header-inner">
<a class="brand" href="{url()}" aria-label="airOS home"><img src="{url('assets/logo.png')}" width="191" height="64" alt="air/OS"></a>
<nav aria-label="Main navigation">{nav}</nav><div class="header-actions">{cta}{reddit}</div></div></header>
<main id="main" class="wrap">{body}</main>
<footer class="site-footer"><div class="wrap footer-inner"><div class="footer-brand"><img src="{url('assets/logo.png')}" width="143" height="48" alt="air/OS">{link('https://www.haiku-os.org/', 'Built on Haiku ↗', 'text-link')}{link(REDDIT, REDDIT_ICON + 'r/air_os on Reddit ↗', 'text-link footer-social')}</div>
<nav aria-label="Footer"><p class="eyebrow">Explore</p><ul>{footer_links}</ul></nav>
<div class="footer-meta"><p class="eyebrow">Status</p><p>Development builds. Independent of the Haiku project.</p><p>Build data refreshed {UPDATED} UTC</p></div></div></footer></body></html>'''
    target = OUT / path / 'index.html'
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(html)

def intro(kicker, title, text, wide=False):
    # A wide intro lets a long title use the full content width.
    return f'<div class="page-intro{" wide" if wide else ""}"><p class="eyebrow">{kicker}</p><h1>{title}</h1><p class="lead">{text}</p></div>'

# Small line icons for the home page's three principles.
ICONS = {
    'chip': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="6" y="6" width="12" height="12" rx="2"/><path d="M9 2v4M15 2v4M9 18v4M15 18v4M2 9h4M2 15h4M18 9h4M18 15h4"/></svg>',
    'apps': '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3" y="3" width="7.5" height="7.5" rx="2"/><rect x="13.5" y="3" width="7.5" height="7.5" rx="2"/><rect x="3" y="13.5" width="7.5" height="7.5" rx="2"/><rect x="13.5" y="13.5" width="7.5" height="7.5" rx="2"/></svg>',
    'loop': '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 12a8 8 0 0 1-13.7 5.6M4 12a8 8 0 0 1 13.7-5.6"/><path d="M18 2.5v4.2h-4.2M6 21.5v-4.2h4.2"/></svg>',
}

def home():
    commits = len({(s['repo'], c['sha']) for s in D['sources'] for c in s['commits']})
    # The new apps on the apps page: every tab but System (reworked Haiku apps); Summit's tab is one app.
    apps = sum(1 if tab.get('summit') else len(tab['items']) for tab in app_tabs()['tabs'] if tab['id'] != 'system')
    # ARM64 boards with a hardware-tested port; boards still in bring-up are not counted.
    boards = sum(1 for d in json.loads((ROOT / 'content/hardware.json').read_text()) if d['chip'].startswith('ARM64') and d['status'] == 'Tested on hardware')
    stats = [(f'{apps}', 'new native apps'), (f'{boards}', 'new ARM64 SBCs supported'), (f'{len(D["sources"])}', 'tracked source branches'), (f'{commits:,}', 'commits in the public changelog')]
    body = f'''<section class="hero"><div class="hero-copy">
{link(url('hardware/#rpi5'), '<span class="dot" aria-hidden="true"></span>New: Raspberry Pi 5 support <span aria-hidden="true">›</span>', 'pill-badge')}
<h1>Built on Haiku.<br>Extended with AI.</h1>
<p class="lead">airOS is an independent, AI-assisted exploration of what Haiku can do — on more devices, with more native apps, and with the same love for a responsive, personal desktop.</p>
<div class="actions">{link(url('downloads/'), 'Explore the downloads', 'button primary')}{link(url('apps/'), 'See it in action <span aria-hidden="true">›</span>', 'button ghost')}</div>
</div></section>
<section class="stats" aria-label="airOS at a glance"><h2>BeOS’s desktop,<br>on more machines.</h2><dl>{''.join(f'<div><dt>{label}</dt><dd>{value}</dd></div>' for value, label in stats)}</dl></section>
<section class="principles"><article>{ICONS['chip']}<h3>More hardware</h3><p>From ARM boards to a desktop workstation, new drivers and ports bring BeOS’s desktop to more places.</p>{link(url('hardware/'), 'See what works ›', 'text-link')}</article><article>{ICONS['apps']}<h3>More everyday apps</h3><p>Browse, listen, watch, capture and create with native applications that feel at home on the desktop.</p>{link(url('apps/'), 'Meet the apps ›', 'text-link')}</article><article>{ICONS['loop']}<h3>A faster feedback loop</h3><p>AI helps investigate unfamiliar code, develop ports and test ideas quickly. Builds, hardware checks and public Git history make progress inspectable.</p>{link(url('changelog/'), 'Follow the changes ›', 'text-link')}</article></section>
<section class="statement"><p class="eyebrow">The foundation</p><div><p class="statement-text">Haiku’s contributors have spent decades building an open-source operating system inspired by BeOS: fast, coherent and thoughtfully designed for personal computing.</p><p class="statement-text">airOS builds on their kernel, desktop and native APIs with device support, desktop improvements and applications. It is an independent fork, with its own development approach.</p>{link('https://www.haiku-os.org/', 'The Haiku Project ↗', 'button ghost')}</div></section>
<section class="release-highlights"><div class="section-heading"><div><p class="eyebrow">October 2026</p><h2>New apps.</h2></div>{link(url('apps/'), 'All apps ›', 'button ghost')}</div><div class="highlight-grid">
<article><a class="highlight-image" href="{url('apps/#office')}"><img src="{url('assets/screenshots/wordcraft.png')}" alt="WordCraft running on Haiku" loading="lazy"></a><span class="tag">Office Suite</span><h3>A new office suite.</h3><p>WordCraft, GridCraft, PDFCraft and DeckCraft: early native ports for documents, spreadsheets, PDFs and presentations.</p>{link(url('apps/#office'), 'Explore the Craft apps ›', 'text-link')}</article>
<article><a class="highlight-image" href="{url('apps/#proton')}"><img src="{url('assets/screenshots/proton-vpn.png')}" alt="Proton VPN on airOS" loading="lazy"></a><span class="tag">Proton</span><h3>Proton apps.</h3><p>Community ports of Proton VPN and Proton Mail Bridge, built by airOS CI and published as rolling releases.</p>{link(url('apps/#proton'), 'Meet the Proton ports ›', 'text-link')}</article>
<article><a class="highlight-image" href="{SUMMIT_SITE}"><img src="{url('assets/screenshots/summit-firefox-addon.png')}" alt="Summit offering to install an extension from Firefox Add-ons" loading="lazy"></a><span class="tag">Summit Browser</span><h3>Native WebKit browser called Summit.</h3><p>Reader mode, PDFs, store extensions, streaming media and native developer tools, for airOS and stock Haiku, and now for Linux too.</p>{link(SUMMIT_SITE, 'Discover Summit ›', 'text-link')}</article>
<article><a class="highlight-image" href="{url('apps/#system')}"><img src="{url('assets/screenshots/mediaconverter.png')}" alt="MediaConverter on airOS" loading="lazy"></a><span class="tag">System</span><h3>The system, reworked.</h3><p>A new MediaConverter with GPU encoding, clearer Media preferences, new Wi-Fi and Bluetooth panels, and Quick Look and network shares in Tracker.</p>{link(url('apps/#system'), 'Explore the system apps ›', 'text-link')}</article></div></section>
<section class="closing"><img src="{url('assets/mark.png')}" alt="" aria-hidden="true"><p class="eyebrow">An experiment you can explore</p><h2>Open source. Ongoing work.<br>A desktop with room to grow.</h2><p>Development builds are available now. Check the hardware notes, try the apps, or follow along in the source.</p><div class="actions">{link(url('downloads/'), 'Get airOS', 'button light')}{link(url('source/'), 'Explore the code ↗', 'button ghost-light')}</div></section>'''
    page('', 'Built on Haiku. Extended with AI.', 'An independent Haiku-based operating system using AI to expand hardware support and native applications.', body)

def capture(id):
    shots = json.loads((ROOT / 'content/screenshots.json').read_text())
    shot = next((s for s in shots if s.get('id') == id), None)
    if shot is None:
        raise ValueError('Missing screenshot: '+id)
    image = url('assets/screenshots/' + shot['file'])
    # Third-party content shown in a capture is credited beside it.
    credit = ' · ' + shot['credit'].replace('{base}', BASE) if shot.get('credit') else ''
    return f'<figure class="feature-capture"><a href="{image}"><img src="{image}" alt="{e(shot["title"]+": "+shot["description"], quote=True)}" loading="lazy" width="{shot["width"]}" height="{shot["height"]}"></a><figcaption>{e(shot["title"])} · {e(shot["captured"])} · {link(shot["source"], "About this capture ↗")}{credit}</figcaption></figure>'

def app_icon(id, size):
    # Real app icons, rendered from each app's HVIF resource by Haiku's icon renderer.
    if not (ROOT / 'static/assets/icons' / (id + '.png')).exists():
        return ''
    return f'<img class="app-icon" src="{url("assets/icons/"+id+".png")}" width="{size}" height="{size}" alt="" loading="lazy">'

def feature_row(item, prefix=''):
    links = link(url(item['page']), f'More about {e(item["title"])} →', 'text-link') if item.get('page') else ''
    links += link(item['source'], 'Feature and port notes ↗', 'text-link')
    if download := item.get('download'):
        label = 'In airOS system builds →' if download == 'downloads/#system' else 'Downloads & availability →'
        links += link(url(download), label, 'text-link')
    links += ''.join(link(x['href'], x['label'], 'text-link') for x in item.get('links', []))
    heading = f'{app_icon(item.get("icon", item["id"]), 56)}<h3>{e(item["title"])}</h3><p>{e(item["text"])}</p>'
    details = f'<ul class="checks">{"".join("<li>"+e(x)+"</li>" for x in item["features"])}</ul><div class="device-links">{links}</div>'
    shots = item.get('screenshots') or ([item['screenshot']] if item.get('screenshot') else [])
    captures = ''.join(capture(id) for id in shots)
    if len(shots) > 1:
        captures = f'<div class="capture-pair">{captures}</div>'
    if shots and item.get('wide'):
        columns = f'<div>{heading}</div><div>{details}</div>{captures}'
    elif shots:
        columns = f'<div>{heading}{details}</div>{captures}'
    else:
        columns = f'<div>{heading}</div><div>{details}</div>'
    wide = ' wide' if item.get('wide') and shots else ''
    return f'<article class="feature-row{wide}" id="{prefix}{item["id"]}">{columns}</article>'

def app_tabs():
    return json.loads((ROOT / 'content/apps.json').read_text())

def tab_summary(tab):
    if tab.get('summit'):
        return 'Chrome and Firefox extension support, hardware-accelerated WebGL and media decoding, developer tools, reader mode, PDF viewing, WebHID and more.'
    if tab.get('summary'):
        return tab['summary']
    return ' · '.join(item['title'] for item in tab['items'])

def applications():
    data = app_tabs()
    summit_data = json.loads((ROOT / 'content/summit.json').read_text())
    body = intro('Made for your desktop', 'Modern support of common tools.', 'Write, listen, build, browse and stay private. Native ports and reworked Haiku tools bring more of your day onto the desktop. Choose a category to see its apps.', wide=True)
    # Without JavaScript these are jump links and every panel stays visible;
    # site.js turns them into tabs whose panels open when selected.
    body += '<nav class="app-tabs" aria-label="Application categories" data-app-tabs>'
    # Items that share an icon (Tracker's features) show it once on the tab.
    icons = lambda tab: ''.join(app_icon(id, 24) for id in (['summit'] if tab.get('summit') else dict.fromkeys(item.get('icon', item['id']) for item in tab['items'])))
    body += ''.join(f'<a href="#{tab["id"]}" data-tab="{tab["id"]}"><span class="tab-icons">{icons(tab)}</span><strong>{e(tab["label"])}</strong><span>{e(tab_summary(tab))}</span></a>' for tab in data['tabs'])
    body += '</nav>'
    for tab in data['tabs']:
        body += f'<section id="{tab["id"]}" class="tab-panel"><div class="section-heading"><h2>{e(tab["heading"])}</h2><span>{e(tab["tag"])}</span></div><p class="section-lead">{e(tab["lead"])}</p>'
        if tab.get('links'):
            body += '<div class="actions panel-actions">' + ''.join(link(url(x['href']) if x.get('internal') else x['href'], e(x['label']), 'button primary' if i == 0 and tab.get('summit') else 'button') for i, x in enumerate(tab['links'])) + '</div>'
        if tab.get('note'):
            body += f'<aside class="note">{e(tab["note"])}</aside>'
        if tab.get('summit'):
            body += capture('summit') + ''.join(feature_row(f, 'summit-') for f in summit_data['features'])
        else:
            body += ''.join(feature_row(item) for item in tab['items'])
        if tab.get('how'):
            steps = ''.join(f'<li><span class="step-number">{i}</span><h3>{e(s["title"])}</h3><p>{e(s["text"])}</p></li>' for i, s in enumerate(tab['how'], 1))
            body += f'<div class="how-it-works"><p class="eyebrow">How it works</p><ol>{steps}</ol></div>'
        body += '</section>'
    body += '<p class="meta">Features and port notes reviewed '+data['reviewed']+'. See each project’s source for current limitations. Found a problem? '+link(url('report/'), 'Report an issue →')+'</p>'
    page('apps/', 'Applications', 'The airOS apps: the Craft office suite, media tools, developer tools, Docker Desktop, the Summit browser, Proton VPN and Proton Mail Bridge, Clipper, AirShot, AirImager, the airCal calendar, Cloud Storage, airDroid for Android apps, and the reworked system apps and preferences.', body)

GOOGLE_POLICY = 'https://developers.google.com/terms/api-services-user-data-policy'
GOOGLE_CONNECTIONS = 'https://myaccount.google.com/connections'

def app_item(id):
    return next(item for tab in app_tabs()['tabs'] for item in tab.get('items', []) if item['id'] == id)

def section(id, title, body):
    return f'<section class="install" id="{id}"><h2>{title}</h2><div>{body}</div></section>'

def bullets(items):
    return '<ul>' + ''.join(f'<li>{x}</li>' for x in items) + '</ul>'

def app_page(id, kicker, lead, sections, description):
    # A page of its own for an app that signs in to other services: what it does and what it does
    # with the account. Google's app registrations use these as the apps' home pages.
    item = app_item(id)
    body = intro(kicker, e(item['title']), lead, wide=True)
    actions = link(url(item['download']), 'Get it with airOS' if item['download'].endswith('#system') else 'Download', 'button primary')
    body += f'<div class="actions app-actions">{actions}{link(url("privacy/#" + id), "Privacy policy", "button")}{link(item["source"], "Source and notes ↗", "button")}</div>'
    body += capture(item['screenshots'][0])
    body += section('features', 'What it does', bullets(e(x) for x in item['features']))
    body += capture(item['screenshots'][1])
    body += ''.join(section(*s) for s in sections)
    page(item['page'], item['title'], description, body)

def aircal():
    app_page('aircal', 'Calendar and tasks', 'A native calendar and to-do app for airOS. Type what you mean, see your days at a glance, and keep everything in sync with the services you already use.', [
        ('accounts', 'Your accounts', '<p>airCal works on its own, with a calendar and a task list kept on your computer. Connect an account to bring in the rest:</p>' + bullets([
            '<strong>Google.</strong> All your Google calendars and Google Tasks lists. You sign in on Google’s page in your browser; airCal never sees your password.',
            '<strong>CalDAV.</strong> iCloud, Fastmail, Nextcloud and other calendar servers.',
            '<strong>Todoist.</strong> Your projects and tasks.']) + '<p>Google sign-in currently needs an OAuth client that you create yourself. ' + link('https://github.com/airos-works/airCal/blob/main/README.md#google-calendar-and-google-tasks', 'How to set it up ↗') + '</p>'),
        ('google-data', 'What airCal does with Google data', '<p>airCal asks Google for access to your calendars and tasks, your name and your email address. It uses them for these things only:</p>' + bullets([
            '<strong>Calendars:</strong> to show your calendars and events, and to create, change and delete the events you edit.',
            '<strong>Tasks:</strong> to show your task lists, and to create, change, complete, move and delete the tasks you edit.',
            '<strong>Name and email address:</strong> to label the account in airCal.']) + f'<p>The data goes directly between your computer and Google. The airOS project has no server in between and never receives it. {link(url("privacy/#aircal"), "Read the privacy policy →")}</p>'),
    ], 'airCal is a native calendar and to-do app for airOS that syncs with Google Calendar, Google Tasks, CalDAV and Todoist.')

def cloud_storage():
    app_page('cloud-storage', 'Included in airOS', 'Keep folders on your computer in sync with the cloud storage you already use. Cloud Storage is part of airOS, in the Deskbar’s Preferences menu.', [
        ('start', 'Setting it up', '<ol><li><strong>Add an account.</strong> Choose the service and sign in, on the service’s own web page or with a user name and password.</li><li><strong>Choose your folders.</strong> Folders you leave unchecked stay in the cloud.</li><li><strong>Start syncing.</strong> Nothing is transferred before this. Your files appear in <code>Cloud Storage</code> in your home folder, or in a folder you choose.</li></ol><p>For Google Drive you can enter an OAuth client of your own. Without one, sign-in uses the shared client of rclone, which its makers are retiring. ' + link('https://rclone.org/drive/#making-your-own-client-id', 'How to make a client ↗') + '</p>'),
        ('safety', 'Careful with your files', bullets([
            'The first sync merges the two sides and deletes nothing.',
            'If a file changed on both sides, both versions are kept.',
            'If your local folder is missing, for example because its disk is not mounted, syncing stops and nothing is deleted in the cloud.',
            'If a sync would delete more than half the files on one side, it stops and asks first.',
            'Removing an account leaves your files where they are, on your computer and in the cloud.'])),
        ('google-data', 'What Cloud Storage does with Google data', f'<p>If you add a Google Drive account, Cloud Storage asks Google for access to the files in your Drive. It lists, downloads, uploads, changes and deletes files there to keep them the same as the folder on your computer, and shows how much storage is used. It needs access to the whole Drive because the files you want to sync were made by other apps.</p><p>Files go directly between your computer and Google. The airOS project has no server in between and never receives them. {link(url("privacy/#cloud-storage"), "Read the privacy policy →")}</p>'),
    ], 'Cloud Storage keeps folders on an airOS computer in sync with Google Drive, Dropbox, OneDrive, Proton Drive, Nextcloud and other services.')

# The date of the policy's last change; update it with the text.
PRIVACY_DATE = '2 January 2027'

def privacy():
    body = intro(f'Last updated {PRIVACY_DATE}', 'Privacy policy', 'The airOS project does not collect your data. airCal and Cloud Storage talk directly to the services you connect, and what they fetch stays on your computer.', wide=True)
    body += f'<aside class="note">This policy covers this website, airCal and Cloud Storage. The Summit browser’s privacy details are on {link(SUMMIT_SITE + "/privacy/", "its own website ↗")}. “We” means the airOS project, an independent open-source project.</aside>'
    body += section('summary', 'In short', bullets([
        '<strong>No airOS account and no server of ours.</strong> airCal and Cloud Storage send us nothing: no files, calendars, sign-ins or usage statistics.',
        '<strong>No advertising and no selling of data.</strong>',
        '<strong>You are in control.</strong> You can remove an account from the app, and withdraw its access at the service, at any time.']))
    body += section('aircal', 'airCal', '<h3>What it accesses</h3><p>Only the accounts you add. With a Google account, airCal asks for:</p>' + bullets([
        '<strong>Your Google calendars</strong> (<code>auth/calendar</code>), to show them and to create, change and delete events when you edit them.',
        '<strong>Your Google Tasks</strong> (<code>auth/tasks</code>), to show your lists and to create, change, complete, move and delete tasks when you edit them.',
        '<strong>Your name and email address</strong> (<code>openid</code>, <code>email</code>, <code>profile</code>), to label the account in airCal.'])
        + '<p>With Todoist or a CalDAV server, it accesses the calendars and tasks of that account in the same way.</p><h3>Where it is kept</h3><p>airCal keeps a copy of your events and tasks on your computer, in <code>~/config/settings/airCal</code>, so that it works offline. Sign-ins are kept in the airOS key store, or in a file only your user account can read if the key store is unavailable.</p><h3>Who receives it</h3><p>Only the service the account belongs to. If you invite people to an event, that service sends them the invitation.</p>')
    body += section('cloud-storage', 'Cloud Storage', '<h3>What it accesses</h3><p>Only the accounts you add. With a Google account, Cloud Storage asks for access to <strong>your Google Drive files</strong> (<code>auth/drive</code>). It uses this to list your folders and to download, upload, change and delete files so that Drive and the folder on your computer stay the same, and to show the storage used. Other services are used in the same way.</p><h3>Where it is kept</h3><p>Synced files are ordinary files in the folder you chose. Sign-ins, settings, a record of the last sync and a log are kept in <code>~/config/settings/CloudStorage</code>, which only your user account can open. Saved sign-ins there are not encrypted, so treat that folder, and any backup of it, as confidential.</p><h3>Who receives it</h3><p>Only the service the account belongs to. Cloud Storage uses the open-source program rclone, which runs on your computer.</p>')
    body += section('settings-sync', 'Settings Sync', '<p>Settings Sync is off until you turn it on. It copies the accounts and settings of your apps, including airCal’s sign-ins, to a hidden folder in the cloud storage account you choose, so that your other computers can use them. They are encrypted on your computer with your passphrase first. Neither we nor the storage service receives the passphrase; it is saved with your sign-ins on each computer.</p><p>airCal’s copy of your Google events and tasks is not included; each computer fetches its own.</p>')
    body += section('google', 'Google user data', f'<p>The use and transfer of information received from Google APIs by airCal and Cloud Storage adheres to the {link(GOOGLE_POLICY, "Google API Services User Data Policy ↗")}, including the Limited Use requirements. In particular, Google user data is:</p>' + bullets([
        'used only for the features described above;',
        'never received by us, so no person working on airOS can read it;',
        'never sold, used for advertising or used to train AI models;',
        'never passed to anyone else, except as you direct: to Google itself, to people you invite, and, encrypted, to the storage account you choose for Settings Sync.']))
    body += section('control', 'Removing access and deleting data', bullets([
        '<strong>In airCal:</strong> open Calendar › Accounts… and remove the account. Its sign-in, events and tasks are removed from your computer. Nothing is deleted at the service.',
        '<strong>In Cloud Storage:</strong> select the account and choose Remove…. Its sign-in is removed and syncing stops. Your files stay on your computer and in the cloud until you delete them.',
        f'<strong>At Google:</strong> removing an account from an app does not withdraw the permission you gave. Do that at {link(GOOGLE_CONNECTIONS, "your Google Account’s connections ↗")}.',
        '<strong>Settings Sync:</strong> to erase what it stored, turn it off on your computers and delete the folder <code>.airos-settings-sync</code> from your cloud storage.',
        'We hold no data about you, so there is nothing for us to delete.']))
    body += section('website', 'This website', f'<p>airos.works has no accounts, cookies, analytics or advertising.</p>' + bullets([
        '<strong>GitHub</strong> hosts the site and its downloads, and receives technical data such as your IP address. Pages with download links also ask GitHub’s public interface for the latest builds.',
        'Links lead to other websites, which have policies of their own.']) + f'<p>See {link("https://docs.github.com/en/site-policy/privacy-policies/github-general-privacy-statement", "GitHub’s privacy statement ↗")}.</p>')
    body += section('contact', 'Changes and questions', f'<p>If this policy changes, the new version appears here with a new date. {link(GITHUB + "/airos-website/commits/main/scripts/build.py", "Earlier versions are in the site’s public history ↗")}.</p><p>For questions, {link(new_issue("haiku", "Privacy"), "open an issue on GitHub ↗")}. Issues are public, so leave out personal details.</p>')
    page('privacy/', 'Privacy policy', 'What airCal, Cloud Storage and the airos.works website do with your data, including Google user data: it stays on your computer and with the services you connect.', body)

def image_asset(target):
    im = next((i for i in D['images'] if i['target'] == target), None)
    return next((a for a in im['assets'] if a['name'].endswith(('.iso.xz', '.img.xz'))), None) if im else None

IMAGE_LABELS = {'x86_64': 'Download the x86-64 ISO', 'arm64': 'Download the ARM64 ISO', 'rpi4': 'Download the Raspberry Pi SD image', 'cubie': 'Download the Cubie SD image', 'apple': 'Download the Apple Silicon image'}

def download_button(device):
    # The static link is the snapshot's build; site.js swaps in a newer one.
    target = device.get('download')
    # A target sync.py doesn't list yet (Apple Silicon) gets no button until it does.
    if not target or not any(i['target'] == target for i in D['images']):
        return ''
    image = image_asset(target)
    href = image['browser_download_url'] if image else url('downloads/#system')
    return f'<div class="actions device-download"><a href="{e(href, quote=True)}" class="button primary" data-image-link="{target}">{IMAGE_LABELS[target]} ↓</a>{link(url("downloads/#system"), "All images", "button")}</div>'

def hardware():
    body = intro('New hardware', 'New places for Haiku.', 'Device support built in the airOS forks. These notes describe tested configurations, with the remaining gaps alongside them.')
    for i, device in enumerate(json.loads((ROOT / 'content/hardware.json').read_text())):
        photo = ''
        if image := device.get('image'):
            image_url = url('assets/hardware/' + image['file'])
            photo = f'''<figure class="device-photo"><a href="{e(image_url, quote=True)}"><img src="{e(image_url, quote=True)}" alt="{e(image['alt'], quote=True)}" width="{image['width']}" height="{image['height']}" loading="lazy"></a><figcaption>Photo: {link(image['source'], e(image['credit']))} · {link(image['license_url'], e(image['license']))}</figcaption></figure>'''
        body += f'''<article class="hardware-row" id="{device['id']}"><div class="device-title"><span class="section-number">{i+1:02d} / {device['chip']}</span><h2>{device['name']}</h2><p>{device['summary']}</p><span class="badge{'' if device['status'] == 'Tested on hardware' else ' untested'}">{device['status']}</span>{photo}{capture(device['screenshot']) if device.get('screenshot') else ''}</div><div><h3>{e(device.get("features_title", "What’s working"))}</h3><ul class="checks">{''.join('<li>'+e(f)+'</li>' for f in device['features'])}</ul><p class="limitations"><strong>Still in progress</strong><br>{device['limits']}</p>{link(url(device['source_path']), e(device['source_label']) + ' →') if device.get('source_path') else link(device['source_url'], 'Follow the bring-up history ↗') if device.get('source_url') else link(GITHUB+'/haiku/blob/master/'+device['source'], 'Read the test notes and history ↗')}{download_button(device)}<div class="device-links">{''.join(link(GITHUB+'/haiku/blob/master/'+item['path'], e(item['label'])+' ↗') for item in device.get('links', []))}</div></div></article>'''
    body += '<aside class="note">Hardware notes reviewed 18 October 2026; the Apple Silicon entries were added on 4 December 2026. A working driver on one board or card does not establish support for every device in the same family. The linked test notes carry the detailed evidence and newer results.</aside>'
    page('hardware/', 'New hardware', 'airOS hardware support for ROCK 5 ITX, Cubie A7S, Radxa Dragon Q8B, Raspberry Pi 5, Raspberry Pi 4, Framework 13, Framework Desktop, a 2017 iMac, an M1 iMac and other M1 Macs, AMD graphics and NVIDIA graphics, NVDEC decoding and NVENC encoding.', body)

def size(n):
    return f'{n / 1048576:.1f} MB' if n >= 1048576 else f'{n / 1024:.0f} KB'

def downloads():
    body = intro('Downloads', 'Make yourself at home.', 'Get an airOS development image, or pick up an individual app for your existing installation.')
    body += '<div class="section-heading"><h2 id="system">The operating system</h2><span>Latest successful published builds</span></div><div class="image-grid">'
    titles = {'x86_64': ('x86-64', 'Intel & AMD PCs', 'ISO image · UEFI / BIOS'), 'arm64': ('ARM64', 'ROCK 5 ITX, Dragon Q8B & UEFI ARM64', 'ISO image · UEFI'), 'rpi4': ('Raspberry Pi 4 & 5', 'A desktop on an SD card', 'SD card image · Pi 4 and Pi 5'), 'cubie': ('Cubie A7S', 'Radxa’s Allwinner A733 board', 'SD card image · Cubie A7S'), 'apple': ('Apple Silicon', 'Macs with the M1 chip', 'Partition image · experimental')}
    for im in D['images']:
        title, subtitle, format = titles[im['target']]
        body += f'<article class="image-card" data-target="{im["target"]}"><span class="section-number">{format}</span><h3>{title}</h3><p>{subtitle}</p><div class="image-download">'
        assets = im['assets']
        image = next((a for a in assets if a['name'].endswith(('.iso.xz', '.img.xz'))), None)
        if image:
            body += link(image['browser_download_url'], 'Download image ↓', 'button primary')
            body += f'<p class="meta">{size(image["size"])} compressed · {im["published"][:10]}</p><div class="asset-extras">'
            # The Apple Silicon release also has its EFI loader (airos-apple-loader.efi).
            extra = {image['name'] + '.sha256': 'SHA-256', 'manifest.json': 'Build manifest'}
            extra |= {a['name']: 'EFI loader' for a in assets if a['name'].endswith('-loader.efi')}
            extra |= {a['name'] + '.sha256': 'Loader SHA-256' for a in assets if a['name'].endswith('-loader.efi')}
            for a in sorted(assets, key=lambda a: list(extra).index(a['name']) if a['name'] in extra else 0):
                if a['name'] in extra:
                    body += link(a['browser_download_url'], extra[a['name']])
            body += link(im['release'], 'Release notes ↗') + '</div>'
        else:
            body += '<p class="availability">Public image coming soon</p>' + link(GITHUB+'/haiku/actions/workflows/airos-images.yml', 'Build status ↗')
        body += '</div></article>'
    body += '</div><aside class="note"><strong>Before installing.</strong> These are experimental development builds. Check the <a href="'+url('hardware/')+'">hardware notes</a> and back up your data. x86 means 64-bit x86 (x86-64); there is no 32-bit image. The ARM64 ISO is for UEFI machines and does not boot the Raspberry Pi or Cubie A7S; one Raspberry Pi SD image starts both the Pi 4 and the Pi 5. Apple Silicon Macs take two files, the image for a partition of the Mac’s SSD and the EFI loader, installed from macOS or Linux on the Mac: see the installation guide. <strong>Write every image with dd or Rufus, not balenaEtcher,</strong> which has corrupted an airOS image without reporting an error. '+link(url('downloads/write/'), 'How to write an image to USB or SD safely →')+' '+link(url('docs/install/'), 'Installing on each platform →')+'</aside>'
    # Each package links back to its feature row on the apps page.
    features = {item['download'].split('#')[1]: item['id'] for tab in app_tabs()['tabs'] for item in tab.get('items', [])
                if item.get('download', 'downloads/#system') != 'downloads/#system'}
    features['summit'] = 'summit'
    body += '<div class="section-heading apps-heading"><h2>Native applications</h2><span>Haiku .hpkg packages</span></div><div class="app-grid">'
    for i, entry in enumerate(D['apps']):
        app = {**entry, **next(a for a in json.loads((ROOT / 'content/project.json').read_text())['apps'] if a['repo'] == entry['repo'])}
        body += f'<article class="app-card" data-repo="{app["repo"]}" id="{app["repo"].lower()}"><span class="app-number">{i+1:02d}</span><h3>{app["name"]}</h3><p>{app["description"]}</p>'
        if app.get('note'):
            body += f'<p class="package-note">{app["note"]}</p>'
        body += '<div class="app-packages">'
        if not app['assets']:
            body += '<p class="availability">No public package published yet.</p>'
            body += link(GITHUB+'/'+app['repo']+'/releases', 'Follow public releases ↗', 'release-fallback')
        else:
            for arch, label in [('x86_64', 'x86-64'), ('arm64', 'ARM64')]:
                assets = [a for a in app['assets'] if a['name'].endswith(arch+'.hpkg')]
                if not assets:
                    body += f'<p>{label}: awaiting a published package.</p>'
                for a in assets:
                    kind = ' · WebKit engine' if a['name'].startswith('summit_webkit') else ''
                    body += link(a['browser_download_url'], f'<span>{label}{kind}</span><small>{size(a["size"])} ↓</small>', 'package-link')
            body += '<div class="app-meta">' + link(app['release'], 'Build details & checksums ↗') + f'<span>{app["published"][:10]}</span></div>'
        body += '</div>'
        if app['repo'] == 'summit':
            body += '<p class="package-note">Using stock Haiku R1/beta6? '+link(GITHUB+'/summit/releases/tag/latest-haiku', 'Get the dedicated x86-64 browser and engine ↗')+'</p>'
            body += '<p class="package-note">On Linux? Summit’s own site has .deb packages for Ubuntu and Debian and .rpm packages for Fedora, x86-64 and ARM64, with GNOME and KDE interfaces: '+link(SUMMIT_SITE+'/download/#linux', 'Get Summit for Linux ↗')+'</p>'
        if target := features.get(app['repo'].lower()):
            body += link(url('apps/#'+target), 'Features, screenshots and port notes →', 'subtle')
        body += '</article>'
    body += '</div><section class="install"><h2>Installing an app</h2><div><p>Choose the package for your architecture. Open it with Haiku’s package installer, or run:</p><pre><code>pkgman install /path/to/package.hpkg</code></pre><p>Packages target airOS unless their release notes say otherwise. For stock Haiku, use the dedicated Summit build. Follow dependency notes and install Summit together with its matching WebKit engine.</p><p>Something not working? '+link(url('report/'), 'Report an issue')+' with the system or the app it affects.</p></div></section>'
    page('downloads/', 'Downloads', 'Download airOS images and native app packages for ARM64 and x86-64.', body)

def write_guide():
    pre = lambda *lines: '<pre><code>' + e('\n'.join(lines)) + '</code></pre>'
    body = intro('Downloads · Writing an image', 'From download to first boot.', 'Every airOS image, ISO or SD, is written the same way: the whole file, byte for byte, onto the whole USB stick or SD card. Check the download first and, where you can, the copy afterwards.')
    body += '''<aside class="note caution"><strong>Don’t use balenaEtcher.</strong> balenaEtcher 2.1.4 silently dropped 2 MB from the middle of the x86-64 image while writing it to a USB stick. It reported success; the stick started the boot loader, which then stopped with “No boot volume found”. The same file written with <code>dd</code> booted normally. Etcher wrote a Pi 4 image correctly, but because the failure gives no warning we don’t recommend it for any airOS image. Use <code>dd</code> on Linux and macOS, and Rufus in DD mode on Windows.</aside>'''
    body += '<section class="install"><h2>Before you start</h2><div><ul>'
    body += '<li>A USB stick or SD card of 8 GB or more. Writing erases everything on it.</li>'
    body += '<li>The ISO images (x86-64 and ARM64) go on a USB stick; the Raspberry Pi (Pi 4 and Pi 5) and Cubie A7S images go on an SD card and boot directly. Apple Silicon Macs are different: their image goes into a partition of the Mac’s SSD, from macOS or Linux on the Mac (' + link(url('docs/install/#apple-silicon'), 'the Apple Silicon guide') + ').</li>'
    body += '<li>Download the image and its <strong>SHA-256</strong> file from the ' + link(url('downloads/#system'), 'downloads page') + ' into the same folder. If your browser renamed the image, such as <code>airos-rpi4(1).img.xz</code>, an older download is in the folder: remove it so you don’t write the wrong file.</li>'
    body += '<li>Check the download. Each command should report <code>OK</code> or print the hash in the SHA-256 file.</li></ul>'
    body += pre('# Linux', 'sha256sum -c airos-x86_64.iso.xz.sha256', '', '# macOS', 'shasum -a 256 -c airos-x86_64.iso.xz.sha256', '', '# Windows (PowerShell)', 'Get-FileHash .\\airos-x86_64.iso.xz')
    body += '<p>Replace <code>airos-x86_64.iso.xz</code> with the image you downloaded throughout this guide.</p></div></section>'
    body += '<section class="install" id="linux"><h2>Linux</h2><div><ol>'
    body += '<li>Insert the stick or card and find its device name. Match the size and model: USB devices are <code>/dev/sdX</code>, built-in card readers <code>/dev/mmcblkN</code>.</li></ol>'
    body += pre('lsblk -o NAME,SIZE,MODEL,TRAN')
    body += '<ol start="2"><li>Unmount any of its partitions your desktop mounted (ignore “not mounted” messages), then decompress and write the image to the <strong>whole device</strong>, not a partition such as <code>sdX1</code>:</li></ol>'
    body += pre('sudo umount /dev/sdX?*', 'xz -dc airos-x86_64.iso.xz | sudo dd of=/dev/sdX bs=4M conv=fsync oflag=direct status=progress', 'sync')
    body += '<p>Double-check the device name: <code>dd</code> overwrites whatever disk you give it without asking. Don’t remove the stick until the prompt returns after <code>sync</code>.</p></div></section>'
    body += '<section class="install" id="macos"><h2>macOS</h2><div><ol>'
    body += '<li>macOS doesn’t include <code>xz</code>. Install it with Homebrew (<code>brew install xz</code>), or extract the image with an archive app such as Keka or The Unarchiver and use <code>if=airos-x86_64.iso</code> in step 3 instead of the pipe.</li>'
    body += '<li>Insert the stick or card, find its disk number by its size, and unmount it:</li></ol>'
    body += pre('diskutil list external', 'diskutil unmountDisk /dev/diskN')
    body += '<ol start="3"><li>Write to the raw device <code>/dev/rdiskN</code> (faster than <code>/dev/diskN</code>). Press Ctrl-T to see progress.</li></ol>'
    body += pre('xz -dc airos-x86_64.iso.xz | sudo dd of=/dev/rdiskN bs=4m', 'diskutil eject /dev/diskN')
    body += '<p>If macOS says the disk isn’t readable, choose <strong>Ignore</strong> or <strong>Eject</strong>, never <strong>Initialize</strong>: macOS can’t read Haiku’s file system, and the disk is fine.</p></div></section>'
    body += '<section class="install" id="windows"><h2>Windows</h2><div><ol>'
    body += '<li>Extract the image with ' + link('https://www.7-zip.org/', '7-Zip') + ': right-click the <code>.xz</code> file and choose <strong>7-Zip → Extract Here</strong>. You get <code>airos-x86_64.iso</code> or an <code>.img</code> file.</li>'
    body += '<li>Run ' + link('https://rufus.ie/', 'Rufus') + ' and choose the stick or card under <strong>Device</strong>. Rufus lists USB devices, including SD cards in a USB reader.</li>'
    body += '<li>Click <strong>Select</strong> and open the extracted file. Leave the other settings alone.</li>'
    body += '<li>Click <strong>Start</strong>. If Rufus asks how to write the image, choose <strong>Write in DD Image mode</strong>. ISO Image mode copies files onto a new FAT partition and the stick won’t boot.</li>'
    body += '<li>Confirm that the device will be erased and wait for <strong>Ready</strong>. If Windows then offers to format the disk, click <strong>Cancel</strong>: Windows can’t read Haiku’s file system, and formatting would erase the image.</li></ol></div></section>'
    body += '<section class="install" id="verify"><h2>Check the copy</h2><div><p>A corrupted write can still look normal, so on Linux and macOS read the image back from the device and compare it with the build. Open the image’s <strong>Build manifest</strong> on the downloads page: <code>image_bytes</code> is the image’s uncompressed size and <code>image_sha256</code> its uncompressed hash.</p>'
    body += pre('# Linux', 'sudo head -c IMAGE_BYTES /dev/sdX | sha256sum', '', '# macOS (insert the disk again if you ejected it)', 'sudo head -c IMAGE_BYTES /dev/diskN | shasum -a 256')
    body += '<p>The printed hash must equal <code>image_sha256</code>. If it doesn’t, write the image again, and try another stick or card if it still differs.</p></div></section>'
    body += '<section class="install" id="booting"><h2>If it doesn’t boot</h2><div><ul>'
    body += '<li><strong>PCs:</strong> turn off Secure Boot in the firmware settings. The airOS boot loader isn’t signed.</li>'
    body += '<li><strong>“No boot volume found”</strong> after the boot loader appears usually means the copy is damaged. Check it as above and rewrite it with <code>dd</code> or Rufus.</li>'
    body += '<li><strong>Raspberry Pi 4, Pi 5 and Cubie A7S:</strong> use the SD image for that board (the Raspberry Pi image starts both Pi models); the ARM64 ISO doesn’t boot any of them. The ' + link(url('hardware/'), 'hardware notes') + ' list what each board supports.</li></ul></div></section>'
    body += '<div class="actions">' + link(url('downloads/#system'), '← Back to the downloads', 'button') + link(url('docs/install/'), 'Install on your platform →', 'button primary') + '</div>'
    page('downloads/write/', 'Writing an image', 'How to write airOS images to a USB stick or SD card with dd on Linux and macOS or Rufus on Windows, why not to use balenaEtcher, and how to check the copy.', body)

REPORT_TEMPLATE = 'airos-issue.yml'

def new_issue(repo, title=''):
    # Each repository's issue form (.github/ISSUE_TEMPLATE/airos-issue.yml) asks for
    # the problem, the hardware platform and details, and crash reports or screenshots.
    query = 'template=' + REPORT_TEMPLATE + ('&title=' + quote(title + ': ') if title else '')
    return f'{GITHUB}/{repo}/issues/new?{query}'

def report_option(href, icon, name, detail, cls='report-option'):
    return f'<a class="{cls}" href="{e(href, quote=True)}">{icon}<span><strong>{e(name)}</strong><small>{e(detail)}</small></span><span class="report-go" aria-hidden="true">↗</span></a>'

def report():
    prefix = GITHUB + '/'
    def repo_of(source):
        if not source.startswith(prefix):
            raise ValueError('No airOS repository in ' + source)
        return source[len(prefix):].split('/')[0]
    groups = []
    for tab in app_tabs()['tabs']:
        if tab.get('summit'):
            groups.append((tab['label'], [('summit', 'summit', 'Summit', 'Browser and WebKit engine')]))
        else:
            groups.append((tab['label'], [(item.get('report_repo') or repo_of(item['source']), item.get('icon', item['id']), item['title'], None) for item in tab['items']]))
    # A repository with several listed parts (the system) gets the part's name as the title's start.
    # `report_repo` sends an app whose fork has no issue tracker yet to another repository's form.
    shared = defaultdict(int)
    for _, items in groups:
        for repo, *_ in items:
            shared[repo] += 1
    body = intro('Report an issue', 'Something not working?', 'Tell us where you saw it. Each part of airOS has its own issue tracker on GitHub: choose one below to open a short form for a new issue.')
    body += '<div class="section-heading"><h2 id="where">Where did you see the problem?</h2></div>'
    mark = f'<img class="app-icon" src="{url("assets/favicon.svg")}" width="48" height="48" alt="">'
    body += report_option(new_issue('haiku'), mark, 'General system', 'Starting up and installing, drivers and hardware, graphics, Wi-Fi, Bluetooth, sound, the desktop, system updates, and the preferences and system apps.', 'report-option report-system')
    for label, items in groups:
        body += f'<h3 class="report-group">{e(label)}</h3><div class="report-grid">'
        for repo, icon, name, detail in items:
            href = new_issue(repo, name if shared[repo] > 1 else '')
            body += report_option(href, app_icon(icon, 40), name, detail or 'airos-works/' + repo)
        body += '</div>'
    body += '<section class="install" id="checklist"><h2>What to have ready</h2><div><p>The form asks for three things. A short, specific report is the most useful.</p><ul>'
    body += '<li><strong>A brief description.</strong> What you did, what happened, and what you expected instead.</li>'
    body += '<li><strong>Your hardware platform and details.</strong> The machine or board, processor, graphics and memory, and your airOS release: run <code>cat /boot/system/data/airos/release</code> in Terminal, or note the image you installed from. For a driver problem, <code>listdev</code> or <code>listusb</code> shows the device.</li>'
    body += '<li><strong>Anything that shows the problem.</strong> When an app crashes, choose <strong>Save report</strong> in the dialog: the <code>.report</code> file is saved on your Desktop. The system log is <code>/var/log/syslog</code>. A screenshot helps too. Drag files into the form to attach them.</li></ul>'
    body += '<p>You need a free GitHub account to open an issue. Issues are public, so leave out passwords, keys and personal details, including in logs and screenshots.</p></div></section>'
    page('report/', 'Report an issue', 'Report a problem with airOS or one of its apps: choose where you saw it and open an issue on GitHub, with your hardware details, crash reports and screenshots.', body)

def sources():
    # No headline or lead: the page's one h1 is its small label.
    body = '<div class="page-intro compact"><h1 class="eyebrow">Source code</h1></div>'
    body += '<aside class="note">Start with <a href="https://github.com/haiku/haiku">upstream Haiku</a> and <a href="https://www.haiku-os.org/">the Haiku project</a>. airOS is an independent, AI-assisted fork; its work is not presented as upstream-approved. Each repository retains its own licence and attribution.</aside>'
    groups = defaultdict(list)
    for s in D['sources']:
        groups[s['group']].append(s)
    for group, items in groups.items():
        body += f'<div class="section-heading"><h2>{group}</h2><span>{len(items)} source branches</span></div><div class="source-list">'
        for s in items:
            ref = s.get('ref', s['branch'])
            label = ref if ref == s['branch'] else f'pinned {ref[:12]}'
            body += f'<article><div><h3>{link(s["url"], e(s["name"])+" ↗")}</h3><p>{e(s["description"])}</p></div><div class="source-ref"><code>{e(label)}</code>'+link(f'https://github.com/{s["repo"]}/commits/{quote(ref)}', 'Git history ↗')+'</div></article>'
        body += '</div>'
    body += f'<p class="meta">Library list from {link(GITHUB+"/airos-ci/blob/"+D["ci_head"]+"/forks/forks.lock.json", "the CI source manifest")}. Only public repositories are listed.</p>'
    page('source/', 'Source code', 'Public airOS source repositories, application code, forks and firmware.', body)

def changelog():
    # One commit can occur on multiple tracked branches. Display it once, preserving
    # every branch membership in the downloadable source snapshot.
    unique = {}
    for s in D['sources']:
        for c in s['commits']:
            key = (s['repo'], c['sha'])
            unique[key] = {**c, 'repo': s['repo'], 'name': s['name']}
    commits = sorted(unique.values(), key=lambda c: (c['date'], c['sha']), reverse=True)
    months = defaultdict(list)
    for c in commits:
        months[c['date'][:7]].append(c)
    (OUT / 'changes.json').write_text(json.dumps(commits))
    for month in [None, *months]:
        records = commits[:100] if month is None else months[month]
        path = 'changelog/' + (month+'/' if month else '')
        title = 'Follow the work.' if month is None else datetime.strptime(month, '%Y-%m').strftime('%B %Y')
        body = intro('Changelog · refreshed every 6 hours', title, 'The airOS work itself: every commit made to our public forks and apps since the project began. Every entry links to the original commit, including fixes, experiments, documentation and merges.')
        body += f'<div class="change-stats"><span><strong>{len(commits):,}</strong> commits archived</span><span><strong>{len(D["sources"])}</strong> source branches</span><span>Updated <strong>{UPDATED}</strong> UTC</span></div>'
        body += '<details class="archive"><summary>Browse the complete archive & scope</summary><p>The main page shows the latest 100 commits. Monthly archives include every collected commit. Only airOS’s own commits are listed: upstream history, the history of imported projects and automated build commits are left out, and remain available in each source repository.</p><div class="month-links">'
        body += ''.join(link(url('changelog/'+m+'/'), f'{m} <small>({len(v)})</small>') for m, v in months.items())
        body += '</div>'+link(url('source/'), 'View all tracked sources →')+'</details>'
        if month is None:
            names = sorted({c['repo'] for c in commits})
            body += f'<div class="change-search" data-changes="{url("changes.json")}" hidden><label>Search all commits<input type="search" placeholder="Try Wi-Fi, Summit or display…"></label><label>Repository<select><option value="">All repositories</option>'+''.join(f'<option>{e(n)}</option>' for n in names)+'</select></label><p class="search-status" role="status"></p></div>'
        body += '<div class="commit-list">'
        for c in records:
            body += f'<article class="commit"><time datetime="{c["date"]}">{c["date"][:10]}</time><div><span class="commit-repo">{e(c["repo"])}</span><h2>{link(c["url"], e(c["subject"]))}</h2></div><code>{c["sha"][:7]}</code></article>'
        body += '</div>'
        if month is None:
            body += '<p class="meta">Showing the latest 100. Search all commits above, or choose a month from the complete archive.</p>'
        else:
            body += link(url('changelog/'), '← Latest changes', 'button')
        page(path, 'Changelog' + (' · '+month if month else ''), 'Automatically refreshed Git history from the airOS forks and apps.', body)

def main():
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / 'static', OUT)
    for build in [home, applications, aircal, cloud_storage, privacy, hardware, downloads, write_guide, report, sources, changelog]:
        build()
    # The developer documentation: Haiku's API differences and the Neural Kit.
    sys.path.insert(0, str(ROOT / 'scripts'))
    import docs
    docs.build(page, url, link, intro, ROOT, GITHUB)
    page('404/', 'Page not found', 'This airOS page could not be found.', intro('404', 'A little off course.', 'This page has moved or does not exist.') + link(url(), 'Back to the project →', 'button primary'))
    shutil.copy(OUT / '404/index.html', OUT / '404.html')
    # The screenshots now live beside their features on the apps page. Older links
    # (including Summit's start page) are sent there rather than to a 404.
    (OUT / 'screenshots').mkdir()
    (OUT / 'screenshots/index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>air/OS</title><link rel="canonical" href="{ORIGIN}/apps/"><meta http-equiv="refresh" content="0; url={url("apps/")}"></head><body><h1>Screenshots have moved</h1><p>{link(url("apps/"), "See them on the apps page →")}</p></body></html>')
    # The Summit page moved to Summit's own website; old links are sent there.
    (OUT / 'summit').mkdir()
    (OUT / 'summit/index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Summit</title><link rel="canonical" href="{SUMMIT_SITE}/"><meta http-equiv="refresh" content="0; url={SUMMIT_SITE}/"></head><body><h1>Summit has moved</h1><p>{link(SUMMIT_SITE, "Visit summitbrowser.works →")}</p></body></html>')
    paths = sorted(p.parent.relative_to(OUT).as_posix().strip('.') for p in OUT.rglob('index.html') if not any(d in str(p) for d in ('/404/', '/screenshots/', '/summit/')))
    (OUT / 'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{ORIGIN}/{p+"/" if p else ""}</loc></url>' for p in paths)+'</urlset>')
    (OUT / 'robots.txt').write_text(f'User-agent: *\nAllow: /\nSitemap: {ORIGIN}/sitemap.xml\n')
    (OUT / '.nojekyll').touch()
    print(f'Built {len(paths)} pages in {OUT}')

if __name__ == '__main__':
    main()
