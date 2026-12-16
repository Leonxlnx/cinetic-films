"""Shared launch review, invoked through queue_run.py after the native cut."""
from desk import *

def deliverables():
    files=(D/'final.mp4',D/'poster.jpg',D/'edit.json',D/'cues.json',D/'matches.json',
        D/'details.json',D/'credits.md',D/'public.txt',D/'README.md')
    return {f.name:dict(bytes=f.stat().st_size,sha256=sha(f)) for f in files}
def metadata():
    detail=read(D/'details.json')
    assert 10<=len(detail)<=15
    assert all(0<=f<2700 and 0<=x<1920 and 0<=y<1080 for f,x,y in detail)
    cues=read(D/'cues.json')
    assert all(type(r['frame']) is int and bool(r['action']) for r in cues)
    frames=[r['frame'] for r in cues]
    assert sorted(set(frames))==frames
    assert all(0<=f<2700 for f in frames)
    plan=read(D/'edit.json')
    assert plan[0]['frame']==0 and plan[-1]['kind']=='brand' and plan[-1]['readable']==2603
    assert all(0<=r['readable']<r['read_until']<=2700 for r in plan if 'line' in r)
    return detail
def prepare():
    parts=metadata()
    args=[sys.executable,'-B',ROOT/'cinetic-studio'/'scripts'/'review.py',D/'final.mp4',
          '--fps',60,'--seconds',45,'--size','1920x1080','--web','--strict-cadence','--max-peak',-1.2,
          '--launch','--edit',D/'edit.json','--cues',D/'cues.json','--auto','--html','--out',P/'launch']
    for point in parts:args+=['--detail',*point]
    return [str(x) for x in args]
def direct():
    direct=read(D/'matches.json')
    cues=read(D/'cues.json')
    assert len(cues)==len(direct)
    for cue,e in zip(cues,direct,strict=True):
        assert all(cue[k]==e[k] for k in ('frame','action'))
        assert e['evidence'] in ('match','weak','ambiguous')
    return sum(e['evidence']=='match' for e in direct)
def launch():
    args=prepare()
    manifest=deliverables()
    count=direct()
    receipt=read(N/'final-receipt.json')
    assert receipt['sha256']==manifest['final.mp4']['sha256']
    assert receipt['poster']['sha256']==manifest['poster.jpg']['sha256']
    assert receipt['picture']['strict_decoded']==2700
    assert not any(result['errors'] for result in receipt['contour'].values())
    guard.budget(D,10)
    logfile=N/'launch-review.log'
    with logfile.open('wb') as fp:
        result=subprocess.run(args,stdout=fp,stderr=subprocess.STDOUT,env={**os.environ,'PYTHONIOENCODING':'utf8'})
    print(logfile.read_text('utf-8','replace')[-2000:],flush=True)
    save(N/'manifest.json',dict(created=now(),files=manifest,direct_matches=count,review_exit=result.returncode))
    guard.budget(D,10)
    if result.returncode:raise SystemExit(result.returncode)
if __name__=='__main__':launch()
