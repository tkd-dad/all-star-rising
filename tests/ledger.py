"""Ledger check for DECISIONS.md (no browser). Fails on:
- an ID used for more than one row (e.g. two PRs both added HOME-11 from the same main),
- a malformed row (wrong number of cells, unknown area prefix, bad ID format, unknown status),
- a Replaced row pointing at an ID that isn't a current decision,
- an ID cited in app/, tests/, build.py or CLAUDE.md that doesn't exist or has been replaced,
- an ID cited inside DECISIONS.md that doesn't exist.
Open-question IDs (Q-NN) are only checked for duplicates: answered questions leave the table but stay in the Log,
and "Q-68" is also SVG path data.
Prints the problems; the last line is [] when clean."""
import re,pathlib
ROOT=pathlib.Path(__file__).resolve().parent.parent
text=(ROOT/'DECISIONS.md').read_text()
bad=[]
cells=lambda l:[c.strip() for c in re.split(r'(?<!\\)\|',l.strip())[1:-1]]

# section of every line, so each table is checked with its own shape
sec=None;rows=[]  # (line no, section, cells)
for n,l in enumerate(text.splitlines(),1):
    if l.startswith('## '):sec=l[3:].strip();continue
    if l.startswith('|') and not re.match(r'\|\s*-',l) and not l.startswith('| ID ') and not l.startswith('| Prefix '):
        rows.append((n,sec,cells(l)))

prefixes={c[0] for _,s,c in rows if s=='Areas'}
if not prefixes:bad.append('no Areas table')
areas={p for p in prefixes}
seen={};current=set();replaced={};others=set()
for n,s,c in rows:
    if s=='Areas':continue
    rid=c[0] if c else ''
    if rid in seen:bad.append(f'line {n}: {rid} is used twice (also line {seen[rid]}); renumber the newer one');continue
    seen[rid]=n
    if s=='Later':
        if not re.fullmatch(r'LATER-\d{2,}',rid) or len(c)!=5:bad.append(f'line {n}: bad Later row {rid!r}')
        others.add(rid)
    elif s=='Open questions':
        if not re.fullmatch(r'Q-\d{2,}',rid) or len(c)!=3:bad.append(f'line {n}: bad open question {rid!r}')
        others.add(rid)
    elif s=='Replaced':
        if len(c)!=4:bad.append(f'line {n}: bad Replaced row {rid!r}');continue
        replaced[rid]=(n,c[2])
    elif s=='In progress' or s=='Log' or s is None:continue
    else:
        m=re.fullmatch(r'([A-Z]+)-(\d{2,})',rid)
        if not m:bad.append(f'line {n}: bad ID {rid!r}');continue
        if m.group(1) not in areas:bad.append(f'line {n}: {rid} uses a prefix missing from the Areas table')
        if not s.startswith(m.group(1)+' '):bad.append(f'line {n}: {rid} is under "{s}"')
        if len(c)!=7:bad.append(f'line {n}: {rid} has {len(c)} cells, needs 7 (escape pipes as \\|)');continue
        if c[5] not in ('live','to build','partly'):bad.append(f'line {n}: {rid} status {c[5]!r} (live, to build or partly)')
        current.add(rid)
for rid,(n,to) in replaced.items():
    if to not in current:bad.append(f'line {n}: {rid} is replaced by {to!r}, which is not a current decision')

known=current|others|set(replaced)
cite=re.compile(r'\b((?:%s)-\d{2,})\b'%'|'.join(sorted(areas|{'LATER'},key=len,reverse=True))) if areas else None
if cite:
    for n,l in enumerate(text.splitlines(),1):
        for rid in cite.findall(l):
            if rid not in known:bad.append(f'DECISIONS.md line {n}: cites {rid}, which does not exist')
    files=[ROOT/'CLAUDE.md',ROOT/'build.py']+[p for p in (ROOT/'app').rglob('*') if p.suffix in ('.js','.html','.css','.py')]+list((ROOT/'tests').glob('*.py'))
    for f in files:
        if f.name=='ledger.py':continue
        for n,l in enumerate(f.read_text(errors='ignore').splitlines(),1):
            for rid in cite.findall(l):
                where=f'{f.relative_to(ROOT)} line {n}'
                if rid not in known:bad.append(f'{where}: cites {rid}, which does not exist')
                elif rid in replaced:bad.append(f'{where}: cites {rid}, which was replaced by {replaced[rid][1]}')

print(f'{len(current)} decisions, {len(others)} later/open, {len(replaced)} replaced')
for b in bad:print('FAIL',b)
print(bad)
