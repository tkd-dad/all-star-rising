"""Builds All Star Rising into dist/ (TECH-03). Run:  python3 build.py
Everything in app/ is source; dist/ is generated and stays out of git.
Fills the page rule (SEC-08): only the page's own inline <script> runs, by its hash; with no script, none runs.
The build fails if any __PLACEHOLDER__ is left."""
import base64,hashlib,pathlib,re,shutil,sys
R=pathlib.Path(__file__).resolve().parent;A=R/'app';D=R/'dist'
CSP=("default-src 'none'; script-src {script}; style-src 'unsafe-inline'; img-src 'self' data: blob:; font-src data:; "
     "connect-src 'self'; manifest-src 'self'; worker-src 'self'; base-uri 'none'; form-action 'none'")
def script_src(page):
    tags=re.findall(r'<script\b([^>]*)>',page,re.I)
    if any(a.strip() for a in tags):sys.exit('build: write the script as a bare <script>, no attributes (SEC-08: it runs by hash)')
    s=re.findall(r'<script>(.*?)</script>',page,re.S|re.I)
    if len(s)>1:sys.exit('build: the page may have only one inline <script> (SEC-08)')
    if re.search(r'<script\b[^>]*\bsrc=',page,re.I):sys.exit('build: no <script src> (SEC-08)')
    return "'sha256-%s'"%base64.b64encode(hashlib.sha256(s[0].encode()).digest()).decode() if s else "'none'"
page=(A/'index.html').read_text(encoding='utf-8')
page=page.replace('__CSP__',CSP.format(script=script_src(page)),1)
left=re.findall(r'__[A-Z_]+__',page)
if left:sys.exit(f'build: placeholders left: {sorted(set(left))}')
if D.exists():shutil.rmtree(D)
D.mkdir()
(D/'index.html').write_text(page,encoding='utf-8')
for f in A.iterdir():   # anything else in app/ (icons, manifest) is copied as is
    if f.name!='index.html':(shutil.copytree if f.is_dir() else shutil.copy2)(f,D/f.name)
print(f'built dist/index.html ({len(page)//1024} KB)')
