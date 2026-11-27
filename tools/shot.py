"""Headless Chrome screenshot harness. CDN three.js requests are served from local node_modules.
usage: python3 shot.py <url-path> <out.png> [width height wait_ms] [js-to-eval-before-shot]
"""
import sys, os, mimetypes
from playwright.sync_api import sync_playwright

ROOT = '/home/claude/hold-the-line'
NM = ROOT + '/tools/node_modules'
path, out = sys.argv[1], sys.argv[2]
w, h, wait = (int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5])) if len(sys.argv) > 5 else (1280, 720, 4000)
js = sys.argv[6] if len(sys.argv) > 6 else None


def cdn(route):
    u = route.request.url
    for pre, local in (('https://cdn.jsdelivr.net/npm/three@0.187.0/', NM + '/three/'),
                       ('https://cdn.jsdelivr.net/npm/@dimforge/rapier3d-compat@0.21.0/', NM + '/@dimforge/rapier3d-compat/')):
        if u.startswith(pre):
            f = local + u[len(pre):].split('?')[0]
            if os.path.exists(f):
                ct = mimetypes.guess_type(f)[0] or 'application/javascript'
                if f.endswith('.js'):
                    ct = 'application/javascript'
                return route.fulfill(path=f, content_type=ct)
    return route.fulfill(status=404, body='nf')


with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': w, 'height': h}, has_touch='touch' in out, is_mobile=False)
    logs = []
    pg.on('console', lambda m: logs.append(f'[{m.type}] {m.text}'))
    pg.on('pageerror', lambda e: logs.append(f'[pageerror] {e}'))
    pg.route('https://cdn.jsdelivr.net/**', cdn)
    if os.environ.get('CSP'):
        def strict(route):
            route.fulfill(path=ROOT + '/game/index.html', content_type='text/html', headers={'content-security-policy': "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com data:; img-src 'self' data: blob:; media-src data: blob:; connect-src 'self'"})
        pg.route('http://localhost:8765/index.html', strict)
    pg.goto('http://localhost:8765/' + path)
    pg.wait_for_timeout(wait)
    if js:
        r = pg.evaluate(js)
        if r is not None:
            print('eval:', r)
        pg.wait_for_timeout(1500)
    pg.screenshot(path=out)
    for l in logs[-25:]:
        print(l[:300])
    b.close()
