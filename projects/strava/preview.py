"""Short development jobs launched through projects/queue_run.py.
Examples in README.md. Image and score components can be rebuilt separately.
"""
import argparse,subprocess,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
def run(script,*args):
    budget(ROOT)
    command=[sys.executable,'-u',str(ROOT/(script+'.py'))]+[str(arg) for arg in args]
    print(' '.join(command),flush=True)
    subprocess.run(command,cwd=ROOT,check=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',required=True)
    p.add_argument('--stage',choices=['look','cut','proof','audio'],required=True)
    p.add_argument('--width',type=int,default=768)
    p.add_argument('--samples',type=int,default=2)
    p.add_argument('--v',nargs='*',type=float)
    a=p.parse_args()
    track=ROOT/'cache'/(a.key+'-mix.wav')
    pic=ROOT/'cache'/(a.key+'-quiet.mp4')
    movie=ROOT/'review'/('strava-'+a.key+'.mp4')
    if a.stage=='look':
        run('trace')
        if a.v:run('sequence','--width',a.width,'--beats',*a.v)
    if a.stage in ('look','audio'):run('score','--out',track)
    if a.stage=='cut':
        if not track.exists():run('score','--out',track)
        run('render','--width',a.width,'--samples',a.samples,'--crf',15,'--out',pic)
        run('inspect_cut','--include-mux','--board-only','--width',a.width,'--out',movie,'--picture',pic,'--mix',track)
    if a.stage=='proof':run('inspect_cut','--width',a.width,'--out',movie)
