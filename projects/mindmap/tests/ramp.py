"""Approximate one moving high-contrast contour before a native render.

This test varies the angle of a virtual edge and uses the actual spatial
jitter and time offsets. Contrast, movement and the exposure transfer are
held constant across columns. It never substitutes for the decoded-film
comparison in exposure.py.
"""
from pathlib import Path
import math,sys,json,time
sys.path.insert(0,str(Path(__file__).parents[1]))
import camera
from space import *
def light(x):
    u=np.clip(x/1.68+.5,0.,1.)
    return (.055+.92*u*u*(3.-2.*u))**1.6
def plan(distance,n,x,c,s):
    t,dx,dy=np.array(camera.native_lattice(n)).T
    pos=x[...,None]+dx*c+dy*s-distance*t
    return light(pos).mean(axis=-1)**.625
# Numerically integrate in time. Keep a separate 10 by 10 area sample
# to make the reference independent of any candidate lattice.
xx=np.linspace(-2.,2.,4001)
yy=np.cumsum(light(xx))*.001
def integrate(x):
    return np.interp(x,xx,yy)+np.minimum(0.,x+2.)*light(-2.)+np.maximum(0.,x-2.)*light(2.)
def reference(distance,x,c,s):
    y0,x0=np.mgrid[:10,:10]/10.-.45
    q=x[...,None]+x0.ravel()*c+y0.ravel()*s
    amount=(integrate(q+distance*.5)-integrate(q-distance*.5))/distance
    return amount.mean(axis=-1)**.625
def measure(f,distance):
    n,w=camera.proof_exposure(f)
    k,_=camera.exposure(f)
    x=np.arange(-distance*.5-1.,distance*.5+1.,.125)
    rms0=[];rms1=[]
    for a in range(0,360,20):
        c=math.cos(math.radians(a));s=math.sin(math.radians(a))
        truth=reference(distance,x,c,s)
        a0=plan(distance,n,x,c,s)
        a1=plan(distance,k,x,c,s)
        for out,v in [(rms0,a0),(rms1,a1)]:
            out.append(round(255*float(np.sqrt(np.mean((v-truth)**2))),3))
    return dict(frame=f,exposure_px=distance,original=n,revised=k,
                rms_before=round(float(np.mean(rms0)),3),rms_after=round(float(np.mean(rms1)),3),
                max_before=max(rms0),max_after=max(rms1))
def picture(f,distance):
    n,w=camera.proof_exposure(f);k,_=camera.exposure(f)
    y,x=np.mgrid[:70,:280].astype('f')
    a=math.radians(26.)
    c=math.cos(a);s=math.sin(a)
    pos=(x-140.)*c+(y-35.)*s
    # Reuse the one-dimensional spatial response across a tilted edge.
    x=np.arange(-distance*.5-2.,distance*.5+2.,.0625)
    responses=[plan(distance,n,x,c,s),plan(distance,k,x,c,s),reference(distance,x,c,s)]
    images=[np.interp(pos,x,row) for row in responses]
    full=np.hstack(images)
    return np.uint8(np.clip(full,0.,1.)*255.+.5)
if __name__=='__main__':
    source=json.loads((C/'sampling-native.json').read_text(encoding='utf-8'))
    focus=(138,1179,567,1286,1407,2013)
    all={r['frame']:r['distance'] for rows in source.values() for r in rows}
    data=[];proof=[]
    for f in focus:
        row=measure(f,all[f]);data.append(row)
        proof.append(picture(f,all[f]))
        print(row,flush=True)
    (C/'ramp.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    cv.imwrite(str(F/'ramp.png'),np.vstack(proof))
