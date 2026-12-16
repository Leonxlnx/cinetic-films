"""Short native comparisons. Full master settings, absolute frame numbers.
Use only one queued test batch at a time. Every proof has its own receipt.
"""
from pathlib import Path
import sys,time,json,argparse
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import master
import cut
import render as r
from clockwork import FPS,T

CLIPS={
   'crane':(2595,2739),  # tracked grain crane, powder mark and physical retreat
   'wide':(2595,2694),   # same particles and visible strokes, earlier wide treatment
   'strike':(6,47),      # depth, solenoid, initial compression and rebound
   'choice':(155,176),   # amber activation at Create Clip
   'numeral':(513,578),  # higher contrast on the 7 as the field releases it
   'touch':(1176,1220),  # cursor and softer snare
   'wipe':(1382,1405),   # dark lettering breaks through the amber step
   'springbase':(1507,1544), # the flat image into the spring scene
   'hand':(457,599),     # held Step count and match to typography
   'gold':(846,929),     # two neighboring bright surfaces intersect in the lens
   'velocity':(1169,1261),
   'move':(1261,1326),   # tabs to the Repeat slider with sample-adaptive blur
   'keys':(1599,1640),
   'roll':(1871,1924),   # about the circumference of the instrument
   'inside':(2274,2314), # inside the powder
}
def compare(studio,folder,key,force):
    a,d=CLIPS[key]
    dest=folder/(key+'.mp4')
    receipt=folder/(key+'.json')
    tag=master.signature()
    if not force and dest.is_file() and receipt.is_file():
        prior=json.loads(receipt.read_text(encoding='utf8'))
        if prior['signature']==tag and prior['sha256']==master.sha(dest):
            print(key,'already complete');return
        raise RuntimeError(f'{key} exists under an earlier recipe. Use a fresh folder.')
    old=cut.result
    boundary=cut.TAKES
    if key=='wide':
        def no_insert(b):
            cam,ex,s,items=old(b)
            if 89.<=b<91.74:cam=cut.dust_camera(b)
            return cam,ex,s,items
        cut.result=no_insert
        cut.TAKES=[t for t in boundary if t!=89.]
    config=master.PARAM
    now=time.perf_counter()
    start=now
    try:
        r.film(studio,dest,a,d,FPS,config['crf'],config['samples'],False,config['preset'])
    finally:
        cut.result=old
        cut.TAKES=boundary
    elapsed=time.perf_counter()-start
    tags=master.check_video(dest,d-a,studio.w,True)
    pts=master.verify_pts(dest,d-a)
    samples=[r.shutter(i/(T*FPS),studio.w) for i in range(a,d)]
    item=dict(clip=key,frames=[a,d],width=studio.w,signature=tag,
              minimum_samples=min(samples),maximum_samples=max(samples),
              seconds=round(elapsed,3),per_frame=round(elapsed/(d-a),4),
              per_sample=round(elapsed/sum(samples),4),pts_error=pts,streams=tags,
              sha256=master.sha(dest))
    receipt.write_text(json.dumps(item,indent=2),encoding='utf8')
    print(f'{key}  {d-a} frames  {sum(samples)} exposures  {elapsed:.1f} seconds',flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('clips',nargs='+',choices=CLIPS)
    args.add_argument('--dir',default='native3')
    args.add_argument('--force',action='store_true')
    a=args.parse_args()
    base=(r.C/a.dir).resolve()
    if not base.is_relative_to(r.C):raise ValueError('Choose a local test folder')
    base.mkdir(exist_ok=True,parents=True)
    s=r.Studio(1920,1)
    r.prepare_stage(s);r.prepare_resonator(s)
    for k in a.clips:compare(s,base,k,a.force)

