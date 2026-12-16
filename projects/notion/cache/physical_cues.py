"""Independent links from photographed poses to the intended source markers."""
from pathlib import Path
import sys,json
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from checks import *
from taro import floor_offset,stride_point
import re
palm=re.search(r"palm=sk.Path\(trace\('(.+?)'\)",(D/'taro.py').read_text('utf8')).group(1)
camera=Probe()
def offsets(i):
    b=beat(i/60.)
    t=(b-52.)*4./7.
    stage=arrival(b,52.,53.52,2.1)
    phase,_,jump=bound(b)
    x,theta,pull=running_frame(b)
    travel=footprints(b,phase)
    q=2*pi*phase
    size=1.14
    ground=369.+15*sin(t*.86)
    floor=ground-125.*jump-123.*ease(b,67.17,68.61,1.78)
    lift=19*sin(q-.67)+4*cos(2*q+1.5)
    y=mix(159.+size*lift,floor-size*floor_offset(phase,theta,travel),stage)
    a=radians(theta)
    gaps=[];inks=[];spots=[]
    for fore in (True,False):
        for far in (False,True):
            tx,ty,tilt=stride_point(fore,far,phase,theta,travel)
            if far:
                tx+=(-24. if fore else 24.)*jump
                ty+=(39. if fore else 56.)*jump
                tilt+=(15. if fore else -8.)*jump
            h=a+radians(tilt)
            level=tx*sin(a)+ty*cos(a)+8.*sin(h)+15.*cos(h)
            delta=8.*sin(h)+15.*cos(h)
            hand=sk.Path(trace(palm))
            hand.transform(sk.Matrix.RotateDeg(degrees(h)))
            edge=float(hand.computeTightBounds().bottom())+2.5
            gaps.append(float(ground-(y+size*level)))
            inks.append(float(gaps[-1]-size*(edge-delta)))
            px=x+pull+size*(tx*cos(a)-ty*sin(a)+8.*cos(h)-15.*sin(h))
            spots.append([px,ground-inks[-1],98.+size*(-3. if far else 2.)])
    return np.array(gaps),np.array(inks),spots
cues=json.loads((D/'cues.json').read_text('utf8'))
matches=[]
for c in cues:
    if not c['action'].startswith('Grass contact'):continue
    i=c['frame']
    f0,p0,_=offsets(i-1);f1,p1,xy=offsets(i)
    touchdown=np.flatnonzero((p0>0.)&(p1<=0.))
    j=touchdown[0] if len(touchdown) else np.argmin(np.abs(f1))
    camera.start();chase(camera,beat(i/60.))
    spot=camera.project(np.array(xy))[j]
    center_visible=bool(0<=spot[0]<=1920 and 0<=spot[1]<=1080)
    row=dict(frame=i,beat=round(beat(i/60.),3),action=c['action'],foot=('near fore','far fore','near hind','far hind')[j],
        prior_gap=round(float(f0[j]),2),gap_at_mark=round(float(f1[j]),2),first_contact=bool(len(touchdown)),prior_ink_gap=round(float(p0[j]),2),ink_gap=round(float(p1[j]),2),
        projected_xy_px=spot.round(1).tolist(),contact_in_gate=center_visible)
    print(i,row['foot'],row['prior_ink_gap'],row['ink_gap'],row['first_contact'],center_visible,row['projected_xy_px'])
    matches.append(row)
(D/'out/grass-cues.json').write_text(json.dumps(matches,indent=2),'utf8')
