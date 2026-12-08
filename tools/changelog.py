"""Reads CHANGELOG.md (REL-01). parse() is there for build.py to put the version and What's new notes in the app later.
Run as a check (REL-01):  python3 tools/changelog.py <PR number>   fails unless the file has an entry for that PR."""
import re,sys,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
HEAD=re.compile(r'^## (\d+) · (\d{4}-\d{2}-\d{2}) · (silent|normal|big)(?: · ([a-z]+))?$')
def parse(path=ROOT/'CHANGELOG.md'):
    out=[];cur=None;fence=False
    for n,line in enumerate(pathlib.Path(path).read_text(encoding='utf-8').splitlines(),1):
        if line.startswith('```'):fence=not fence;continue
        if fence:continue
        if line.startswith('## '):
            m=HEAD.match(line)
            if not m:sys.exit(f'CHANGELOG.md line {n}: heading should be "## <PR> · <YYYY-MM-DD> · <silent|normal|big>[ · <screen>]", got: {line}')
            cur={'v':int(m[1]),'date':m[2],'level':m[3],'go':m[4] or '','title':'','pic':'','app':[]};out.append(cur);continue
        if cur is None:continue
        if line.startswith('Title:'):cur['title']=line[6:].strip()
        elif line.startswith('Picture:'):cur['pic']=line[8:].strip()
        elif re.match(r'- App:',line):cur['app'].append(line[6:].strip())
    seen=set()
    for e in out:
        w=f"CHANGELOG.md entry {e['v']}: "
        if e['v'] in seen:sys.exit(w+'the same version twice')
        seen.add(e['v'])
        if e['level']=='silent' and e['app']:sys.exit(w+'a silent entry has no App: lines')
        if e['level']=='normal' and not 1<=len(e['app'])<=3:sys.exit(w+'a normal entry needs 1 to 3 App: lines')
        if e['level']=='big' and (not e['title'] or not 2<=len(e['app'])<=4):sys.exit(w+'a big entry needs a Title: and 2 to 4 App: lines')
        if e['go'] and e['level']!='big':sys.exit(w+'only a big entry names a screen')
    if not out:sys.exit('CHANGELOG.md has no entries')
    return out
if __name__=='__main__':
    es=parse()
    if len(sys.argv)>1:
        n=int(sys.argv[1])
        if not any(e['v']==n for e in es):sys.exit(f'CHANGELOG.md has no entry for PR {n}. Add "## {n} · <date> · <silent|normal|big>" on top (see the top of CHANGELOG.md).')
        print(f'CHANGELOG.md has an entry for PR {n}')
    else:print(f"CHANGELOG.md ok: {len(es)} entries, top is version {es[0]['v']}")
