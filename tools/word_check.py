"""Word check (SEC-12): fails if a word from the private list appears anywhere in the repo, without printing the word.
The list lives only in the PRIVATE_WORDS GitHub secret (one word or phrase per line, # for comments). Matching ignores letter case and only matches whole words.
Run:  PRIVATE_WORDS="$(cat my_list.txt)" python3 tools/word_check.py      (checks every file git tracks, plus file names)
With no list set it passes with a note, so PRs from forks and the time before the secret is added don't fail."""
import os,re,subprocess,sys,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
def words(raw):return [w.strip() for w in raw.splitlines() if w.strip() and not w.strip().startswith('#')]
def pattern(ws):return re.compile(r'(?<![\w])(?:'+'|'.join(re.escape(w).replace(r'\ ',r'\s+') for w in sorted(ws,key=len,reverse=True))+r')(?![\w])',re.I)
def scan(ws,root=ROOT):
    """[(path or None, line)] for every hit. path is None when the file name itself matches (never shown)."""
    pat=pattern(ws);hits=[]
    files=subprocess.run(['git','ls-files','-z'],cwd=root,capture_output=True,check=True).stdout.decode().split('\0')
    for f in filter(None,files):
        if pat.search(f):hits.append((None,0));continue
        try:text=(root/f).read_text(encoding='utf-8')
        except (UnicodeDecodeError,FileNotFoundError,IsADirectoryError):continue   # images, fonts
        for m in pat.finditer(text):hits.append((f,text.count('\n',0,m.start())+1))   # whole text, so a phrase wrapped over two lines still matches
    return hits
if __name__=='__main__':
    ws=words(os.environ.get('PRIVATE_WORDS',''))
    if not ws:print('word check (SEC-12): no PRIVATE_WORDS list here, skipped. Add it as a repo secret (SECURITY.md).');sys.exit(0)
    hits=scan(ws)
    if not hits:print(f'word check (SEC-12): ok, none of the {len(ws)} private words appear in the repo.');sys.exit(0)
    print(f'word check (SEC-12): {len(hits)} place(s) contain a word from the private list. The word is not shown here.')
    if os.environ.get('GITHUB_ACTIONS'):print('Places are not listed here: the log is public, and a place would point at the word. Run this on your computer to see them.')
    else:
        for f,n in hits:print(f'  {f}:{n}' if f else '  (a file name matches)')
    print('Replace it with made-up data (TECH-09), or if it is a false alarm, remove that word from the list.')
    sys.exit(1)
