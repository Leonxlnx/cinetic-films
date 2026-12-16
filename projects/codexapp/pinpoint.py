"""Measure where the editorial paths cross the working site's own hit area.
Time is in outer frames. Positions use units of the procedural mark's radius.
No rendering.
"""
from gate import *
import math,re

def margin(uv):
    u,v=uv
    return min(236./282.-abs(u),218./282.-abs(v))
def root(path,a,b):
    ca,cb=margin(path(a)),margin(path(b))
    assert ca*cb<0.,(a,b,ca,cb)
    for i in range(42):
        x=.5*(a+b)
        if margin(path(x))*ca>0.:a=x
        else:b=x
    return .5*(a+b)
def report():
    room()
    source=(H/'mount.js').read_text('utf-8-sig')
    assert all(f'radius*({d}/282)'in source for d in (472,436))
    cues={a['frame']:a['action']for a in load(H/'cues.json')}
    data={}
    for f,span,path in [
       (17,(10.,22.),lambda t:showpage(None,t).pointer),
       (1056,(1040.,1071.),exit_tip),
       (1184,(1183.,1190.),sweep),
       (1352,(1336.,1385.),sweep)]:
        hit=root(path,*span)
        data[f]=dict(action=cues[f],boundary=round(hit,5),position=[round(z,6)for z in path(hit)],
                     offset_frames=round(f-hit,5),offset_ms=round((f-hit)/.060,2))
    for f,h in [(1928,T1),(1937,T1),(2201,T2),(2211,T2)]:
        u,v=contact_position(h)
        x,y,w,scale,r,*_=position_touch(f)
        cx,cy,lens,alpha=lens_state(x+r*u,y+r*v,f,h)
        pad=margin(((cx-x)/r,(cy-y)/r))*r
        data[f]=dict(action=cues[f],depth=round(indent(f,h),4),center_clearance=round(pad,3),
                     lens_clearance=round(pad-lens,3),width=round(w/scale,4))
    for h in (T1,T2):
        u,v=contact_position(h)
        pts=[]
        for i in range(-336,153):
            t=h+i/16.
            x,y,w,scale,r,*_=position_touch(t)
            cx,cy,a,k=lens_state(x+r*u,y+r*v,t,h)
            if k>.01:
                pad=margin(((cx-x)/r,(cy-y)/r))*r
                pts.append((pad-a,t,k))
        pad,t,k=min(pts)
        data['min'+str(int(h))]=dict(frame=t,clearance=round(pad,3),opacity=round(k,3))
    save(V/'pinpoint.json',data)
    for f in data:print(f,data[f])
if __name__=='__main__':report()
