"""One queue slot for the full scored 720p revision and native closure proof.

Run again with identical arguments when a resumable chunk ends. The guard
and process caps are inherited through each of the child processes.
"""
from pathlib import Path
import sys,time,json,subprocess,argparse
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
from guard import gentle,budget
gentle()
from build import info

def invoke(script,*args):
    subprocess.run([sys.executable,str(BASE/(script+'.py')),*map(str,args)],check=True)
def score(name,width,temporal):
    invoke('build','--name',name,'--width',width,'--samples',4,'--temporal',temporal,'--crf',14,'--seconds',1320)
def review(name,folder,width):
    path=BASE/(name+'.mp4')
    dims=f'{width}x{width*9//16}'
    invoke('audit',path,'--size',dims,'--fps',60,'--minimum',40,'--max-peak',-1,'--auto','--html','--radius',5,
           '--width',256,'--cues',BASE/'cues.json','--out',folder)
def main(args):
    started=time.monotonic()
    path=BASE/(args.name+'.mp4')
    folder=BASE/args.proof
    folder.mkdir(exist_ok=True,parents=True)
    if not args.only_proofs:
        score(args.name,args.width,args.temporal)
        state=json.loads((BASE/'parts'/args.name/'state.json').read_text('utf8'))
        if 'output' not in state:return
    tags=info(path)
    print('Quick checks',tags,flush=True)
    if time.monotonic()-started>1350:
        print('Run again with --only-proofs after the slot',flush=True)
        return
    review(args.name,folder,args.width)
    if time.monotonic()-started>1460:
        print('Run vision.py separately for the contact detail',flush=True)
        return
    invoke('vision','--name',args.name,'--proof',args.proof,'--closure')
    if time.monotonic()-started<1500:invoke('soundmap','--name',args.name,'--proof',args.proof)
    if time.monotonic()-started<1220:invoke('readability','--name',args.name,'--proof',args.proof)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='draft-d')
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--temporal',type=int,default=5)
    p.add_argument('--proof',default='audit-d')
    p.add_argument('--only-proofs',action='store_true')
    main(p.parse_args())
