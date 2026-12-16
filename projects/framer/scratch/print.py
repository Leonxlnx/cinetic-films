"""Queue one complete short study, including the editorial board."""
from pathlib import Path
import sys,time,shutil,json
from argparse import ArgumentParser
project=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(project))
from director import Scene
from score import Mix,PREVIEW
from proof import run
from art import *
import hashlib
def main(stem,width,quality):
    silent=S/(stem+'-quiet.mp4')
    final=S/(stem+'.mp4')
    restore=S/('variant-'+stem)
    restore.mkdir(exist_ok=True)
    records={}
    for file in sorted(project.iterdir()):
        if file.suffix not in ['.py','.vert','.frag','.glsl']:continue
        sha=hashlib.sha256(file.read_bytes()).hexdigest()
        records[file.name]=sha
        frozen=restore/file.name
        if frozen.exists():
            if frozen.read_bytes()!=file.read_bytes():raise ValueError('Changed source '+file.name)
        else:shutil.copyfile(file,frozen)
    if not silent.exists():
        stage=Scene(width,quality)
        stage.film(silent,0,504)
    if not final.exists():
        s=Mix(8.4,PREVIEW)
        s.valley()
        s.bake(silent,final)
    run(final)
    (restore/'manifest.json').write_text(json.dumps({'files':records,'result':hashlib.sha256(final.read_bytes()).hexdigest()},indent=2),encoding='utf-8')
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('stem')
    a.add_argument('-w',type=int,default=800)
    a.add_argument('-q',type=int,default=1)
    args=a.parse_args()
    main(args.stem,args.w,args.q)
