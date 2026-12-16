"""Projection notebook for edit decisions. No GL context and no video."""
from common import *
from motion_rig import sheet,delta
from exposure import *
import json,itertools
from math import degrees

def iris():
    # Project the two landmarks on the cornea at the last three normal
    # positions and their counterparts on the glass. The small amount of
    # refraction on the opening shot has receded before this exchange.
    def bird_light(t,x,y):
        pose,phase=opening(t)
        q=np.array((31.41,7.61,12.16))+np.array((3.17,3.09,1.63))*[x,y,sqrt(1.-x*x-y*y)]
        d=1.-.84*soft(-15.,34.,q[0])
        v=rz(.033*sin(phase-.22)*d)@q
        v[1]-=1.46*d*sin(phase)
        return pose.point(v)
    def lens_light(t,x,y):
        pose,act=aperture_shot(t)
        a=soft(.03,.714,act.aperture)
        q=np.array((x,y))
        # Iterations account for the actual direction to the observer.
        eye=pose.a+pose.mat()[2]*pose.focal/pose.s
        for _ in range(4):
            w=np.array((*OC,20.722+act.extend+2.10*(1.-(q@q))))
            w[:2]+=16.48*q
            v=eye-w
            q=mix(np.array((x,y)),np.array((.226+.264*pose.lamp,.289))-.071*v[:2]/v[2],a)
        return pose.point(w)
    data=[]
    for x,y,a,b in [(.31,.41,.052,.074),(.078,.452,.0157,.0799)]:
        path=[bird_light(t,x,y) for t in (54.,55.,56.)]+[lens_light(t,a,b) for t in (57.,58.)]
        speeds=np.diff(np.asarray(path),axis=0)
        data.append(dict(positions=np.round(path,3).tolist(),steps=np.round(speeds,3).tolist()))
    return data

def photogram():
    # Ensure each of the twelve physical exposures can be identified with the
    # moving subject. Check both the per-pose crop and intervening positions.
    samples=[]
    for u in np.linspace(.0,11.,67):
        pose,phase=burst(u)
        q=tip_sample(phase)
        pixels=pose.point(q)
        margin=np.r_[pixels.min(0),np.array((1920,1080))-pixels.max(0)]
        samples.append([round(u,4),*np.round(margin,3).tolist()])
    return dict(extrema=np.round(np.asarray(samples)[:,1:].min(0),2).tolist(),states=samples[::6])

def slots():
    # World point for each half-width and the tick center on the hardware.
    tiles=glyphs('Twelve frames.',76.,weight=472,space=-.024)
    info=[]
    for i,gl in enumerate(tiles[:12]):
        p=np.array(strip_attr(622.,i,gl)[:4])
        pose,act=review_shot(623.)
        q=pose.point((-(LCD[0]+(i-5.5)*3.29),LCD[1]-18.04,-13.126))
        expected=np.r_[q,(.227+.137*float(i==0))*pose.s,(1.04+.392*float(i==0))*pose.s]
        info.append(dict(i=i,center=p[:2].tolist(),error=(expected-p).tolist()))
    traces=np.array([window_layout(k,tiles)[:12,:4] for k in range(418,623)])
    dots=np.array([[-1,-1],[1,-1],[-1,1],[1,1]])
    corners=traces[:,:,None,:2]+traces[:,:,None,2:4]*dots
    vel=np.linalg.norm(np.diff(corners,axis=0),axis=-1).max(axis=(1,2))
    peak=max(abs(np.asarray([x['error'] for x in info])).flatten())
    reads={}
    for lo,hi in [(419,449),(449,466),(466,488),(488,512),(512,573),(574,622)]:
        local=vel[lo-419:hi-419]
        reads[lo]=[int(lo+np.argmax(local)),round(float(local.max()),2)]
    window=traces[448-418:469-418]
    original=np.asarray([[strip_attr(k,i,gl)[:4] for i,gl in enumerate(tiles[:12])] for k in range(448,469)])
    def clearance(rows):
        x=rows[:,:,0];w=rows[:,:,2]
        return float(np.min(x[:,1:]-w[:,1:]-x[:,:-1]-w[:,:-1]))
    last=window_layout(622.,tiles)
    selector_error=np.abs(last[12,:4]-last[0,:4])
    assert last[12,10]>.999 and last[0,10]<.001
    before=clearance(original);after=clearance(window)
    print('Window clearances before and after',round(before,3),round(after,3),flush=True)
    assert after>1.5 and selector_error.max()<.01
    return dict(details=info,max_error=float(peak),motion=reads,narrowest_before=before,narrowest_after=after,
                stop_position_error=selector_error.tolist())

def slot_lip():
    # Compare screen-space outlines across the outgoing paper and incoming
    # chrome. The two setups have different anchors, scales and focal lengths.
    bottom,act=reading(1517.999)
    top,act=deliver(1518.)
    def projected_line(p,y,z):
        a,b=p.point([[-25.,y,z],[25.,y,z]])
        x=np.array([.0,960.,1920.])
        return a[1]+(x-a[0])*(b[1]-a[1])/(b[0]-a[0])
    a=projected_line(bottom,CH*.5,-CT*.5)
    b=projected_line(bottom,CH*.5,CT*.5)
    p=projected_line(top,34.14,-7.655)
    q=projected_line(top,34.19,-7.062)
    centers=.5*(a+b)-.5*(p+q)
    out=dict(leading=[a.tolist(),b.tolist()],chrome=[p.tolist(),q.tolist()],line_center_error=centers.tolist())
    print('Edge to chrome offsets left/center/right',np.round(centers,3).tolist(),flush=True)
    assert abs(centers).max()<3.0
    return out

def machine_stops():
    down=np.array([(t,shutter_shot(t)[1].shutter) for t in np.arange(155.,169.,.01)])
    key=np.array([(t,review_shot(t)[1].printKey) for t in np.arange(883.,900.,.02)])
    step=[]
    last=int(round(scrub(649.)))
    for t in np.arange(650.,823.,.025):
        x=scrub(t);i=int(round(x))
        if i!=last:
            step.append([float(np.round(t,3)),i]);last=i
    from scipy.optimize import brentq
    clear=brentq(lambda t:feed_distance(t)+CARD[1]-CH*.5-34.23,1774.,1796.)
    def wing(t):
        pp,phase,_=flight(t)
        edge=tip_sample(phase)[37]
        return pp.point(edge)[1]-pp.point([.0,.0,.0])[1]
    middle=[brentq(lambda t:sheet(t).index-5.5,*x) for x in [(1810.,1867.),(1882.,1949.),(1971.,2015.),(2300.,2354.)]]
    return dict(shutter=down[down[:,1].argmax()].tolist(),key=key[key[:,1].argmax()].tolist(),detents=step,
                release=clear,near_wing_crossing=brentq(wing,220.,229.),tilt_midpoints=middle)

def rays_on_plane(p,z):
    offsets=np.array([[0.,0.],[1920.,0.],[0.,1080.],[1920.,1080.],[960.,540.]])
    eye=np.array(p.a)+p.mat()[2]*p.focal/p.s
    rays=np.c_[(offsets-p.xy)*[1.,-1.],np.full(len(offsets),-p.focal)]@p.mat()
    depth=(z-eye[2])/rays[:,2:]
    q=eye+rays*depth
    return q,offsets

def registration():
    # The paper-to-relief join is a projective handoff, not a texture wipe.
    before=[]
    for t in (1050.,1079.,1094.,1095.):
        p=press_motion(t)
        q,off=rays_on_plane(p,.016)
        h=imprint_matrix(t)
        rays=np.c_[(off-[960.,540.])*[1.,-1.],np.ones(5)]@h.T
        xy=rays[:,:2]/rays[:,2:]
        before.append([t,float(np.abs(q[:,:2]-xy).max())])
    support=[];walk=[]
    for t in np.arange(1095.,1350.1,1.):
        pose=press_motion(t)
        q1,off=rays_on_plane(pose,1.557)
        q2,off=rays_on_plane(pose,.016)
        support.append(np.max(np.abs(np.r_[q1,q2][:,:2]),axis=0))
        v=pose.point(q1)
        if t not in [1095.,1182.,1265.]:
            step=np.linalg.norm(pose.point(prev)-off,axis=-1)
            walk.append([int(t),float(step.max())])
        prev=q1
    support=np.asarray(support)
    ranges=[]
    for lo,hi in [(1095,1182),(1182,1265),(1265,1291),(1291,1309),(1309,1325),(1325,1340),(1340,1350)]:
        here=np.array([x for x in walk if lo<=x[0]<hi])
        largest=here[here[:,1].argmax()]
        support_bound=support[lo-1095:hi-1095].max(0)
        ranges.append(dict(start=lo,end=hi,max_screen_step=largest.tolist(),field_extents=support_bound.tolist()))
    cover=support.max(0)
    p=press_motion(1350.);q,off=rays_on_plane(p,1.557)
    stock,_=reading(1350.)
    match=stock.point(ORIGIN+RIB*q)
    err=float(np.abs(match-off).max())
    return dict(flat=before,relief_to_stock_error=err,field_half_extent=cover.tolist(),limits=[66.5,58.],ranges=ranges)

def angles():
    rows=[]
    for start,end in [(1800,1882),(1882,1969),(1969,2050),(2300,2363)]:
        points=[sheet(t) for t in range(start,end)]
        windows=[]
        for idx,g in itertools.groupby(points,key=lambda k:k.slot):
            items=list(g)
            windows.append([idx,items[0].frame,items[-1].frame])
        rows.append(windows)
    return rows

def report():
    values=dict(iris=iris(),burst=photogram(),strips=slots(),stops=machine_stops(),slot=slot_lip(),plate=registration(),tilt=angles())
    (P/'paths.json').write_text(json.dumps(values,indent=2),encoding='utf8')
    print('Eye contacts',values['iris'][0])
    print('Margin left, top, right, bottom',values['burst']['extrema'])
    print('Scale max alignment error',values['strips']['max_error'],'speed',values['strips']['motion'])
    print('Button and dial stops',values['stops'])
    v=values['plate']
    print('Relief join',max(row[1] for row in v['flat']),v['relief_to_stock_error'],'field',v['field_half_extent'])
    for a in v['ranges']:print(a['start'],a['max_screen_step'])
    print('Twelve-slot runs',[[r[0] for r in seq] for seq in values['tilt']])
    return values

if __name__=='__main__':report()
