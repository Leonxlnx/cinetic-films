"""One command from the workspace root. Each heavy step gets a separate serial ticket."""
import os,subprocess,sys
from pathlib import Path
import argparse
ROOT=Path(__file__).resolve().parents[2]
PYTHON=ROOT/'.venv/Scripts/python.exe'
QUEUE=ROOT/'projects/queue_run.py'
STAGE=ROOT/'projects/spotify/edition.py'
def process():
    p=argparse.ArgumentParser()
    p.add_argument('action',choices=['all','resume','group','fragment','assets','audio','assemble','audit'])
    p.add_argument('index',nargs='?')
    p.add_argument('--force',action='store_true',help='Repaint even when the previous fragment still matches its source files.')
    p.add_argument('--retry',help='ID of the latest unsuccessful gate job.')
    args=p.parse_args()
    retry=args.retry
    if os.environ.get('CINETIC_JOB_CAPPED')=='yes':
        raise RuntimeError('This coordinator obtains each queue ticket itself. Invoke it from the workspace root outside queue_run.py.')
    if args.action in ('all','resume'):
        steps=[['assets'],['audio']] if args.action=='all' else []
        steps.extend([['group',str(i)] for i in range(5)])
        steps.append(['assemble'])
    elif args.action in ('group','fragment'):
        if args.index is None:p.error('Supply a group or fragment number.')
        steps=[[args.action,args.index]]
    else:steps=[[args.action]]
    for step in steps:
        cmd=[str(PYTHON),str(QUEUE),'spotify']
        if retry:cmd+=['--retry',retry];retry=None
        cmd+=['--',str(PYTHON),str(STAGE),*step]
        if args.force:cmd+=['--force']
        rc=subprocess.run(cmd,cwd=ROOT)
        if rc.returncode:raise SystemExit(rc.returncode)
if __name__=='__main__':process()
