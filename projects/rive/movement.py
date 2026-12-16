"""Numerical choreography studies. No pixel or video output."""
from film import *

def geometry(f):
    if f<1754:
        x,y,h,gap=performance.camera(f);v=replace(live(f),spread=gap)
    else:v,x,y,h=performance.played(f)
    return (np.stack([points(v,side) for side in (-1,1)])*(h/960)+np.array((x,y))),v
def trace():
    frames=np.arange(1391,2074)
    state=[geometry(f) for f in frames]
    art=np.stack([x[0] for x in state])
    motion=np.max(np.linalg.norm(np.diff(art,axis=0),axis=-1),axis=(1,2))
    peak=np.array([v[1].bass for v in state])
    highs=np.array([v[1].highs for v in state])
    gaps=np.abs(art[:,1,30,0]-art[:,0,30,0])
    faces=np.abs(art[:,1,12,0]-art[:,1,30,0])
    drift=np.r_[motion,motion[-1]]
    records=[]
    for a,b in [(1391,1432),(1432,1471),(1471,1506),(1506,1542),(1542,1578),(1578,1626),(1626,1663),(1663,1694),(1694,1718),
                (1718,1755),(1755,1793),(1793,1877),(1877,1903),(1903,1911),(1911,1925),(1998,2020),(2020,2073)]:
        click=(frames>=a)&(frames<b)
        slew=drift[click]
        times=frames[click]
        n,w=gate(int((a+b)//2))
        spacing=slew*(w/n)
        q99=float(np.quantile(spacing,.98))
        lead=times[int(np.argmax(slew))]
        where=int(np.argmax(peak[click]));when=int(np.argmax(highs[click]))
        records.append(dict(range=[a,b],speed99=round(float(np.quantile(slew,.99)),2),max_speed_at=int(lead),
            expected_step=round(q99,2),n=n,width=w,minimum_gap=round(float(gaps[click].min()),1),
            minimum_face=round(float(faces[click].min()),1),bass_f=int(times[where]),high_f=int(times[when])))
        print(f'{a} {b} speed {slew.max():5.1f} @ {lead:4d}, step {q99:4.2f}, median {np.median(spacing):4.2f}, '
              f'gap {gaps[click].min():4.0f}, width {faces[click].min():4.0f}')
    save(N/'control-motion.json',records)
def extremes():
    for low,high in [(0,0),(.7,0),(0,.62),(.7,.62)]:
        v=Voice(play=1,bass=low,highs=high)
        a=points(v,1)
        p0=a[30,0]
        p1=a[12,0]
        print('low',low,'high',high,'edge',round(p1,1),'face',round(p1-p0,1),'gap',round(2*p0,1))
if __name__=='__main__':trace();extremes()
