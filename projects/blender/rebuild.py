"""Re-cut Aperture offline under the workspace's serial rendering gate.

From the workspace root, for example

    .venv/Scripts/python.exe projects/blender/rebuild.py cut2 --show
    .venv/Scripts/python.exe projects/blender/rebuild.py cut2
    .venv/Scripts/python.exe projects/blender/rebuild.py scratch --proof
    .venv/Scripts/python.exe projects/blender/rebuild.py mechanism --project-only

The default path uses existing 5.2 modifier meshes and sampled keyframes. A
project rebuild also refreshes those source caches from the editable model.
Each picture run and the brief finishing pass enter the same gate separately.
"""
from pathlib import Path
from dataclasses import dataclass
import argparse,sys,os,subprocess,re,json,hashlib
P=Path(__file__).resolve().parent
ROOT=P.parents[1]
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
DEFAULT=(0,432,493,1025,1455,1885,2212,2457,2700)

@dataclass(frozen=True)
class Step:
    name:str
    args:tuple
    marks:tuple=()
    def cmd(self,python):
        return [python,str(P.parent/'queue_run.py'),'blender','--',python,str(P/self.args[0]),*self.args[1:]]

def label(slug):
    if not re.fullmatch('[a-zA-Z][a-zA-Z0-9_]{0,26}',slug):
        raise ValueError('Use letters, digits or underscores and start with a letter')
    return 'rev_'+slug

def planned_comps():
    """Use the accepted shot boundaries rather than a fixed repeating GOP."""
    manifests=[]
    for path in (P/'frames'/'aperture').glob('????-????.json'):
        if not re.fullmatch('[0-9]{4}-[0-9]{4}',path.stem):continue
        row=json.loads(path.read_text(encoding='utf-8-sig'))
        if 'samples' in row:manifests.append((row['start'],row['end']))
    manifests.sort()
    full=bool(manifests) and manifests[0][0]==0 and manifests[-1][-1]==2700
    sequential=all(a[1]==b[0] for a,b in zip(manifests,manifests[1:]))
    if full and sequential:return manifests
    return list(zip(DEFAULT,DEFAULT[1:]))

def preferred():
    meta=P/'proofs'/'poster-source'/'poster.json'
    if meta.is_file():return json.loads(meta.read_text(encoding='utf-8-sig'))['frame']
    return 2399

def labels(first,end):
    pts={0,43,63,149,239,256,347,370,428,455,472,493,508,561,656,
         657,687,806,852,881,963,1065,1066,1148,1209,1293,1312,1393,1455,
         1513,1577,1686,1762,1817,1858,1965,1966,1978,2078,2097,
         2151,2185,2212,2293,2399,2457,2539,2588,2613,2621,2636,2699,
         preferred()}
    return [str(x) for x in sorted(pts|{first,end-1}) if first<=x<end]

def batch(commands):
    args=['batch.py']
    for command in commands:
        if len(args)>1:args.append('::')
        args.extend(command)
    return tuple(args)

def steps(name,proof=False,project=False,project_only=False):
    out=P/'proofs'/name
    video=P/'frames'/name
    spec=f'proofs/{name}'
    if project or project_only:
        # Keep each build in its own files. Native cache refresh is opt-in.
        plain=f'frames/{name}/plain.blend'
        linked=f'{spec}/aperture.blend'
        plan=name+'_photo'
        yield Step('mechanism',batch([
                ['markings.py'],
                ['native.py','evaluations.py'],
                ['native.py','model.py','--dest',f'frames/{name}/mechanism.blend'],
                ['shotplan.py',plan],
                ['native.py','model.py','--dest',plain,'--plain','--photography',f'source/{plan}.json'],
                ['portable.py',plain,linked],
                ['native.py','inspect_project.py',linked,name,'--source-plan',f'source/{plan}.json'],
                ]),(out/'aperture.blend',out/'reopen.json'))
    if project_only:return
    if proof:
        yield Step('proof',batch([
            ['render.py',name,'0','2700','-w','896','-q','.43','--crf','15.2',
             '--preset','veryfast','--force-cuts'],
            ['mix.py',name,'0','2700','--head','0','900','1800'],
            ['cues.py',name],['covers.py','--trial',name]
            ]),(out/'mix.json',out/'cut.mp4',out/'matches.json',out/'cues.json'))
        return
    for a,b in planned_comps():
        stem=f'{a:04d}-{b:04d}'
        yield Step(stem,('render.py',name,str(a),str(b),'-w','1920','-q','1',
                         '--crf','13.7','--preset','medium','--force-cuts',
                         '--save',*labels(a,b)),
                   (video/(stem+'.json'),video/(stem+'.mp4')))
    yield Step('join',('assemble.py',name),(video/'0000-2700.mp4',video/'0000-2700.json'))
    yield Step('score',('mix.py',name,'0','2700','--head','0','900','1800'),
               (out/'cut.mp4',out/'matches.json',out/'mix.json'))
    yield Step('check',batch([
        ['cues.py',name],['audit.py',name,'--review'],['quality.py',name],
        ['covers.py','--frame',str(preferred()),'--reel',name,'--replace']
        ]),(out/'verification.json',out/'quality'/'check.json',out/'poster.jpg',
            out/'strips.json',out/'cues.json'))

def note(name,proof,project,project_only):
    # A small inventory detects a change to the writing or the camera during
    # a resumed edit. Media identity is checked again inside each process.
    sizes={}
    for path in [*P.glob('*.py'),*(P/'studio').glob('*'),*(P/'source'/'icons').glob('*.svg')]:
        if not path.is_file() or path.suffix not in ('.glsl','.vert','.frag','.py','.svg'):continue
        key=path.relative_to(P).as_posix()
        sizes[key]=hashlib.sha256(path.read_bytes()).hexdigest()
    return dict(name=name,proof=proof,project=project,project_only=project_only,
                poster=preferred(),inputs=sizes)

def run(slug,proof=False,project=False,project_only=False,show=False,resume=False):
    if proof and project_only:raise ValueError('Choose a project build or a proof')
    name=label(slug)
    out=P/'proofs'/name
    video=P/'frames'/name
    seq=list(steps(name,proof,project,project_only))
    if show:
        print('Rebuild',name,'under projects/blender/proofs')
        for q in seq:print(q.name,' ',subprocess.list2cmdline(q.cmd(sys.executable)))
        return
    import queue_run
    if any(v[0]=='blender' for v in queue_run.snapshot()):
        raise RuntimeError('A Blender project job is already using or waiting for the gate')
    record=note(name,proof,project,project_only)
    manifest=out/'rebuild.json'
    if resume:
        if not manifest.is_file():raise ValueError('Choose the name of an existing interrupted rebuild')
        if json.loads(manifest.read_text(encoding='utf-8-sig'))!=record:
            raise ValueError('Editing sources or intended output changed. Use a fresh name')
    else:
        if out.exists() or video.exists():raise FileExistsError('Use a new reel name')
        out.mkdir(parents=True)
        video.mkdir(parents=True)
        manifest.write_text(json.dumps(record,indent=2))
    for stage in seq:
        if resume and all(p.exists() and p.stat().st_size>0 for p in stage.marks):
            print('Keep completed stage',stage.name)
            continue
        if resume and any(p.exists() for p in stage.marks) and stage.name!='check':
            raise FileExistsError('Interrupted within '+stage.name+'. Use a fresh reel name')
        print('Queueing',stage.name,flush=True)
        subprocess.run(stage.cmd(sys.executable),cwd=ROOT,check=True)
        missing=[p for p in stage.marks if not p.is_file() or p.stat().st_size==0]
        if missing:raise FileNotFoundError(missing)
    print('Finished',out)

if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__,formatter_class=argparse.RawDescriptionHelpFormatter)
    a.add_argument('slug')
    a.add_argument('--proof',action='store_true',help='Fast 896x504 full-length study')
    a.add_argument('--project',action='store_true',help='Also rebuild model and regenerate Blender caches')
    a.add_argument('--project-only',action='store_true',help='Rebuild model and regenerate Blender caches alone')
    a.add_argument('--show',action='store_true',help='Print the commands without running them')
    a.add_argument('--resume',action='store_true',help='Continue after the last complete run')
    run(**vars(a.parse_args()))
