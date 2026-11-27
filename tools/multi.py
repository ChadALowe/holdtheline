"""Run several JS steps in one session, screenshot after each. usage: multi.py WxH steps.json"""
import sys, json, os
sys.argv += ['', '']
from playwright.sync_api import sync_playwright
import importlib.util
spec = importlib.util.spec_from_file_location('shot_cdn', os.path.join(os.path.dirname(__file__), 'shot.py'))
w, h = map(int, sys.argv[1].split('x'))
steps = json.load(open(sys.argv[2]))
ROOT = '/home/claude/hold-the-line'; NM = ROOT + '/tools/node_modules'
import mimetypes
def cdn(route):
    u = route.request.url
    for pre, loc in (('https://cdn.jsdelivr.net/npm/three@0.187.0/', NM + '/three/'), ('https://cdn.jsdelivr.net/npm/@dimforge/rapier3d-compat@0.21.0/', NM + '/@dimforge/rapier3d-compat/')):
        if u.startswith(pre):
            f = loc + u[len(pre):].split('?')[0]
            if os.path.exists(f): return route.fulfill(path=f, content_type='application/javascript')
    return route.fulfill(status=404, body='nf')
CSPH = "default-src 'self'; script-src 'self' 'unsafe-inline' 'wasm-unsafe-eval' https://cdn.jsdelivr.net; style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com data:; img-src 'self' data: blob:; media-src data: blob:; connect-src 'self'"
with sync_playwright() as p:
    b = p.chromium.launch(executable_path='/usr/bin/google-chrome', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
    pg = b.new_page(viewport={'width': w, 'height': h}, has_touch=os.environ.get('TOUCH') == '1')
    logs = []
    pg.on('console', lambda m: logs.append(f'[{m.type}] {m.text}'[:300]) if m.type in ('error', 'warning') and 'stall' not in m.text else None)
    pg.on('pageerror', lambda e: logs.append(f'[pageerror] {e}'[:400]))
    pg.route('https://cdn.jsdelivr.net/**', cdn)
    pg.route('http://localhost:8765/index.html', lambda r: r.fulfill(path=ROOT + '/game/index.html', content_type='text/html', headers={'content-security-policy': CSPH}))
    pg.goto('http://localhost:8765/index.html')
    for _ in range(120):
        if pg.evaluate('() => !!window.__game'): break
        pg.wait_for_timeout(500)
    pg.evaluate('() => window.__game.deploy()')
    pg.wait_for_timeout(500)
    for st in steps:
        r = pg.evaluate('async () => {' + st['js'] + '}')
        if r is not None: print(st.get('shot', ''), '->', r)
        if st.get('wait'): pg.wait_for_timeout(st['wait'])
        if st.get('shot'): pg.screenshot(path=st['shot'])
    for l in logs[-20:]: print(l)
    b.close()
