"""Alternate registered ending for the macro move, in still exposures."""
from machine import *
from frame import *
import return_to_subject as subject
import finale
from PIL import Image

import numpy as np
EYE=finale.hero(2326.)
def center(o):
    return tuple(x+o['radius']*q for x,q in zip(o['center'],o['aim']))
def fwd(f):
    old=subject.macro_source(f)
    if f<2052.:return old
    # Hold the angular domain of the world on the final 3:1 lens cut.
    # Same time, pose, aim, patch size, illumination and material offset.
    landing=curve(f,2198.,2325.,(.36,.03,.24,1.))
    slow=curve(f,2052.,2325.,(.29,.693,.805,.48))
    t=(2052.-1862.)/60.
    begin=.65+.334*t
    target_time=mix(begin,EYE['time'],slow)
    ax=mix(-.163,EYE['aim'][0],landing)
    ay=mix(-.494,EYE['aim'][1],landing)
    if f<2198.:
        ax,ay=old['aim']
    before=center(old)
    at=center(EYE)
    spot=before if f<2198. else mix2((960.,535.),at,landing)
    out={**old,'time':target_time,'aim':(ax,ay),
         'center':tuple(v-old['radius']*w for v,w in zip(spot,(ax,ay)))}
    for key in ('pose','light','dark','shift','squeeze'):
        out[key]=mix(old.get(key,0.),EYE.get(key,0.),landing)
    return out
def beam_visible():
    import study
    def point(f,key):
        cam=study.camera(f)
        path=study.solve(study.thickness(f),cam.mag)
        s=study.propagation(f)
        if key=='in':origin,d,u=path.a,path.source,-s
        elif key=='outer':origin,d,u=path.a,path.first,s
        else:origin,d,u=path.c,path.second,s-path.delay
        return cam.point(study.add(origin,study.times(d,u)))
    def show(t):return 0.<t[0]<1920. and 0.<t[1]<1080.
    for key,lo,hi in [('in',1186,1355),('outer',1355,1661),('inner',1418,1661)]:
        trajectory=[(i,point(i,key)) for i in range(lo,hi) if show(point(i,key))]
        first,last=trajectory[0],trajectory[-1]
        print(key,first,last)
def report():
    print('eye calibration',EYE)
    for f in (2052.,2076.,2115.,2150.,2199.,2234.,2260.,2280.,2300.,2315.,2322.,2325.):
        old=subject.macro_source(f)
        new=fwd(f)
        print('%6d spot (%d,%d) -> (%d,%d) time %.3f -> %.3f; speed %.3f; dark %.4f'%(
            f,*center(old),*center(new),old['time'],new['time'],60.*(fwd(f+.5)['time']-fwd(f-.5)['time']),new['dark']))
    print('target',center(EYE))
    beam_visible()
def proof_spot(ed):
    """The two luminance and motion candidates at different design poses."""
    require_gate()
    width=596
    h=round(9.*width/16.)
    board=Image.new("RGB",(2*width,4*h),(5,8,12))
    records=[]
    for j,f in enumerate((2199,2266,2325,2326)):
        for k,fn in enumerate((subject.macro_source,fwd)):
            if j<3:
                state=fn(f)
                def view(s):
                    s.take('orb',**state)
            else:
                state=EYE
                view=finale.draw
            rgba=ed.sample(f,view)
            picture=Image.fromarray(rgba).convert("RGB")
            tile=picture.resize((width,h),Image.Resampling.LANCZOS)
            board.paste(tile,(k*width,j*h))
            records.append([f,k,center(state)])
            if j==3:
                board.paste(tile,(width,j*h))
                break
    board.save(P/'proofs'/'macro-return.jpg',quality=96,subsampling=0)
    print(heartbeat(),'macro pair',records,flush=True)
if __name__=="__main__":report()

