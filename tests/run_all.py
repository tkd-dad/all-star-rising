"""Runs every test (build first: python3 build.py). A test passes when it exits cleanly and its last line is [].
Usage: python3 tests/run_all.py [name ...]"""
import subprocess,sys,pathlib,time
T=pathlib.Path(__file__).resolve().parent
TESTS=['ledger','smoke']
pick=sys.argv[1:] or TESTS;bad=[]
for n in pick:
    t0=time.time()
    try:p=subprocess.run([sys.executable,str(T/f'{n}.py')],capture_output=True,text=True,timeout=240)
    except subprocess.TimeoutExpired:print(f'FAIL {n}: timed out');bad.append(n);continue
    out=(p.stdout or '').strip().splitlines();last=out[-1] if out else ''
    ok=p.returncode==0 and last=='[]'
    print(f"{'ok  ' if ok else 'FAIL'} {n} ({time.time()-t0:.0f}s)")
    if not ok:bad.append(n);print('\n'.join(out[-8:]));print((p.stderr or '')[-1500:])
print('\nall passed' if not bad else f'\nfailed: {", ".join(bad)}');sys.exit(1 if bad else 0)
