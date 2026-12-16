"""Local rebuild, one queue ticket at a time. This controller never renders."""
from pathlib import Path
import subprocess as sp
import sys

ROOT=Path(__file__).resolve().parents[2]
PY=ROOT/'.venv'/'Scripts'/'python.exe'
Q=ROOT/'projects'/'queue_run.py'
MASTER=Path(__file__).with_name('master.py')
SEQUENCE=('prepare','memory','search','depth','phone','check','track','lift','valley','copy','join')

def main():
    args=sys.argv[1:]
    force='--force' in args
    args=[a for a in args if a!='--force']
    if any(a not in SEQUENCE for a in args):
        raise SystemExit('Expected chapter names from '+' '.join(SEQUENCE))
    for part in args or SEQUENCE:
        cmd=[str(PY),str(Q),'photos','--',str(PY),'-X','utf8',str(MASTER),part]
        if force and part not in ('prepare','join'):cmd.append('--force')
        print('Queueing',part,flush=True)
        sp.run(cmd,cwd=ROOT,check=True)
if __name__=='__main__':main()

