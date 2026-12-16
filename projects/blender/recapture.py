"""Re-photograph signed samples from the locked edit under updated sources.

Changes made during the staggered export should affect only later material.
This program compares the full RGBA against the earlier in-memory digest. A
failure leaves an actual comparison image for inspection. This test is local
to a specific working machine and is not a requirement on other GL drivers.
"""
from pathlib import Path
import math,sys,os,time,json,hashlib,argparse
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import direction as D
from render import active_sources,utc,entry
from PIL import Image
D.load()

def verify(name='aperture',end=1025):
    q=entry(name)
    records=P/'frames'/q
    path=P/'proofs'/q/'recapture'
    path.mkdir(exist_ok=True,parents=True)
    guard.budget(P,10)
    latest=active_sources()
    report=dict(end_exclusive=end,started=utc(),sources=latest,segments=[],mismatches=[])
    began=time.perf_counter()
    count=0
    with D.Director(1920) as studio:
        report['device']=studio.eye.ctx.info['GL_RENDERER']
        for manifest in sorted(records.glob('????-????.json')):
            m=json.loads(manifest.read_text(encoding='utf-8-sig'))
            if 'samples' not in m or m['start']>=end:continue
            if (m['width'],m['height'],m['quality'])!=(1920,1080,1.):
                raise ValueError(manifest.name)
            changes=sorted([f for f,d in m['sources'].items() if latest.get(f)!=d])
            frames=[]
            for key,source in m['samples'].items():
                f=int(key)
                if f>=end:continue
                if count%16==0:guard.budget(P,10)
                a=studio.shoot(f)
                sha=hashlib.sha256(a).hexdigest()
                same=sha==source['digest']
                frames.append(dict(frame=f,sha256=sha,identical=same))
                if not same:
                    report['mismatches'].append(f)
                    Image.fromarray(a).convert('RGB').save(path/f'{f:04d}.png')
                count+=1
            report['segments'].append(dict(segment=manifest.name,frames=frames,changed_sources=changes))
            print(manifest.name,'re-exposed',len(frames),'frames after changes to',changes,flush=True)
    if not count:raise ValueError('No signed samples')
    report.update(count=count,ended=utc(),seconds=round(time.perf_counter()-began,2))
    (path/'checks.json').write_text(json.dumps(report,indent=2))
    print('Compared',count,'RAW samples, mismatches',report['mismatches'])
    if report['mismatches']:raise ValueError('Review the re-exposed samples')

if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--name',default='aperture')
    a.add_argument('--end',type=int,default=1025)
    verify(**vars(a.parse_args()))
