"""Two short finishing tests sharing one queue slot."""
from pathlib import Path
import subprocess as sp
import sys
ROOT=Path(__file__).resolve().parents[1]
def run(*a):
    p=sp.run([sys.executable,*map(str,a)])
    if p.returncode:print('Subtest failed',*a,flush=True)
    return p.returncode
s=run(ROOT/'master.py','theorem-f','-w','960','-q','1','--crf','13','--retain','theorem-d')
if not s:
    s+=run(ROOT/'contacts.py','theorem-f')
    s+=run(ROOT/'match_audio.py','theorem-f')
s+=run(ROOT/'scratch'/'stock_b.py')
sys.exit(s)
