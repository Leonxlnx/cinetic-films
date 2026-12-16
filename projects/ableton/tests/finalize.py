"""Assemble a new native candidate and review it in a bounded queue ticket.
The same command resumes checks that did not fit the active time budget.
A valid existing movie is reused. A stale one always needs a new filename.
"""
from pathlib import Path
import sys,time,re,json,subprocess as sp,hashlib,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
from master import ROOT,guard,sha
from clockwork import FRAMES

CACHE=ROOT/'cache'
FOLDER=CACHE/'master'
def stage_list(path,tag):
    name=str(path.relative_to(ROOT))
    opts=['--movie',name,'--tag',tag]
    return [
        ('poster',18,['poster.py','--movie',name,'--out',f'frames/cover-{tag}.jpg']),
        ('shortlist',45,['poster.py','--movie',name,'--choices','--out',f'frames/posters-{tag}.jpg']),
        ('audit',325,['tests/audit.py',name,tag]),
        ('cycle',20,['tests/cycle.py',*opts]),
        ('covers',70,['cover.py','--movie',name]),
        ('scrub',22,['tests/scrub.py',*opts]),
        ('dynamics',56,['tests/dynamics.py',*opts]),
        ('reader',45,['tests/reader.py',*opts]),
        ('press',34,['tests/press.py',*opts]),
        ('loops',74,['tests/loops.py',*opts]),
        ('seams',218,['tests/seams.py',name,'--tag',tag]),
        ('integrity',160,['tests/integrity.py',*opts]),
        ('standalone',98,['tests/standalone.py'])
    ]
def signature(stage,command,movie_hash):
    required=['master.py','poster.py',command[0]]
    if stage in ('cycle','audit','integrity'):required+=['tests/decoded.py','cues.json']
    if stage in ('integrity','standalone'):required+=['tests/rebuild.py']
    if stage=='standalone':required+=['acquire.py','materials.json','pattern.py','One-hit.mid','reference.json']
    if stage=='cycle':required+=['tests/midi.py','One-hit.mid']
    if stage=='audit':
        required+=['proof.py','contacts.json','../../cinetic-studio/scripts/review.py']
    parts=[(file,sha(ROOT/file)) for file in required]
    return hashlib.sha256(json.dumps([parts,command,movie_hash],sort_keys=True).encode()).hexdigest()
def save(path,data):
    temp=path.with_suffix('.partial')
    temp.write_text(json.dumps(data,indent=2),encoding='utf8')
    temp.replace(path)
def prepare(path,existing):
    if not path.is_file():
        if existing:raise FileNotFoundError(path)
        master.assemble(FOLDER,path)
    mux=json.loads((FOLDER/'mux.json').read_text(encoding='utf8'))
    if master.signature()!=mux['signature'] or sha(path)!=mux['sha256']:
        raise ValueError('This movie differs from the verified output. Use a new candidate name.')
    if sha(master.checked_score())!=mux['score'] or sha(ROOT/'cues.json')!=mux['recipe']:
        raise ValueError('The score or cues changed. Assemble a fresh candidate.')
    master.check_video(path,FRAMES,1920,True)
    master.verify_pts(path,FRAMES)
    return mux

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--tag',default='candidate')
    parser.add_argument('--movie',help='Check an already assembled movie in this project')
    parser.add_argument('--minutes',type=float,default=22.)
    parser.add_argument('--only',nargs='+',help='Limit this run to selected check names')
    options=parser.parse_args()
    tag=options.tag
    if not re.fullmatch('[a-zA-Z0-9_-]+',tag):parser.error('Use a short identifier')
    if not 1.<=options.minutes<=25.:parser.error('Set an active budget of 1 to 25 minutes')
    start=time.monotonic()
    path=(ROOT/(options.movie or f'cache/{tag}.mp4')).resolve()
    if not path.is_relative_to(ROOT) or path.suffix.lower()!='.mp4':parser.error('Use a project-local MP4')
    stages=stage_list(path,tag)
    if options.only and set(options.only)-{q[0] for q in stages}:parser.error('Unknown stage')
    guard.budget(ROOT)
    mux=prepare(path,options.movie is not None)
    print('Verified mux',path,mux['sha256'],flush=True)
    file=CACHE/f'checks-{tag}.json'
    if file.exists():
        state=json.loads(file.read_text(encoding='utf8'))
        if state['movie']!=mux['sha256']:raise ValueError('That tag already identifies a different candidate.')
    else:
        state=dict(movie=mux['sha256'],file=path.name,score=mux['score'],checks={})
        save(CACHE/f'mux-{tag}.json',mux)
    done=state['checks']
    first=True
    for stage,estimate,command in stages:
        if options.only and stage not in options.only:continue
        fingerprint=signature(stage,command,mux['sha256'])
        check=done.get(stage,{})
        if check.get('code')==0 and check.get('signature')==fingerprint:
            print('Already checked',stage,flush=True)
            continue
        elapsed=time.monotonic()-start
        if not first and elapsed+estimate>options.minutes*60.:
            print(f'Checkpoint after {elapsed:.1f} s. Repeat the command to continue from {stage}.',flush=True)
            break
        first=False
        guard.budget(ROOT)
        t0=time.monotonic()
        print('Checking',stage,flush=True)
        cmd=[sys.executable,str(ROOT/command[0]),*command[1:]]
        job=sp.run(cmd,cwd=ROOT)
        done[stage]=dict(code=job.returncode,seconds=round(time.monotonic()-t0,2),signature=fingerprint)
        save(file,state)
    failed=[name for name,log in done.items() if log['code']]
    unchecked=[s for s,_,c in stages if s not in done or done[s]['signature']!=signature(s,c,mux['sha256'])]
    state.update(failed=failed,remaining=unchecked,complete=not failed and not unchecked)
    save(file,state)
    print('Remaining',unchecked,'failed',failed,flush=True)
    return int(bool(failed))

if __name__=='__main__':sys.exit(main())

