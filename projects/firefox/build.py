"""Offline Firefox rebuild. Run this dispatcher directly from the workspace."""
from pathlib import Path
import argparse,sys,subprocess
ROOT=Path(__file__).resolve().parent
WORKSPACE=ROOT.parents[1]
def submit(script,*args):
    command=[sys.executable,'projects/queue_run.py','firefox','--',sys.executable,'projects/firefox/'+script,*args]
    print(' '.join(command),flush=True)
    subprocess.run(command,cwd=WORKSPACE,check=True)
def build(opt):
    if opt.check:
        return submit('production.py','check')
    if opt.proof:
        return submit('production.py','proof')
    if opt.review:
        return submit('screening.py')
    submit('production.py','cached' if opt.cached else 'prep')
    for batch in [('open','lift'),('search','translate','split'),('register','reveal','capture','entry','signature')]:
        submit('master.py','reel',*batch,'--force')
    submit('production.py','finish','--crf',str(opt.crf),'--preset',opt.preset)
if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    mode=args.add_mutually_exclusive_group()
    mode.add_argument('--check',action='store_true',help='Check the local source files and tool versions only')
    mode.add_argument('--proof',action='store_true',help='Render the short-width review copy with the current score and cached illustrations')
    mode.add_argument('--review',action='store_true',help='Decode and check the existing master')
    mode.add_argument('--cached',action='store_true',help='Rebuild all reels and audio, keeping the prepared fields, relief, plate and wallpaper')
    args.add_argument('--crf',type=float,default=15.)
    args.add_argument('--preset',default='fast')
    build(args.parse_args())

