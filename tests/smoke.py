"""Smoke test: dist/index.html opens over http (like Pages) at phone (390px) and computer (1280px) width, with no page
errors, no CSP complaints and no request leaving the page's own site (SEC-08). Screenshots go to tests/out/.
The last line is [] when clean."""
import functools,http.server,os,pathlib,re,threading
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path(__file__).resolve().parent.parent;OUT=ROOT/'tests'/'out';OUT.mkdir(exist_ok=True)
bad=[]
CHROME={'executable_path':os.environ['CHROME']} if os.environ.get('CHROME') else {}   # a Chromium other than Playwright's own
page_src=(ROOT/'dist'/'index.html').read_text(encoding='utf-8')
if not re.search(r'<meta http-equiv="Content-Security-Policy" content="default-src \'none\';',page_src):bad.append('no page rule (SEC-08)')
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
H=functools.partial(Quiet,directory=str(ROOT/'dist'))
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),H);threading.Thread(target=srv.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{srv.server_port}/'
with sync_playwright() as p:
    b=p.chromium.launch(**CHROME)
    for name,w,h in (('phone',390,844),('computer',1280,800)):
        pg=b.new_page(viewport={'width':w,'height':h})
        pg.on('pageerror',lambda e:bad.append(f'{name}: page error {e}'))
        pg.on('console',lambda m:m.type=='error' and bad.append(f'{name}: console error {m.text}'))
        pg.on('request',lambda r:not r.url.startswith(url) and not r.url.startswith('data:') and bad.append(f'{name}: request to {r.url}'))
        pg.goto(url);pg.wait_for_load_state('networkidle')
        if pg.title()!='All Star Rising':bad.append(f'{name}: title is {pg.title()!r}')
        pg.screenshot(path=str(OUT/f'smoke_{name}.png'))
        print(name,'ok')
    b.close()
srv.shutdown()
print(bad)
