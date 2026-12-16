"""Calibrate a traveling studio reflection to the actual case surface."""
from cut import *
import json

CUT=2216.
def trace(points,part=2,frame=CUT):
    h,d,m,*_=closing(frame/60./BEAT)
    pose=m[part]
    data=np.load(ASSETS/'airpods.npz')[f'part{part}'].astype('f8')
    world=data[:,:3]@pose[:3,:3].T+pose[:3,3]
    screen=world[:,:2]*(d*540./h)/(d-world[:,2:])
    screen=screen*np.array([1.,-1.])+[480,270]
    uv=screen.reshape(-1,3,2)
    lo=uv.min(1);hi=uv.max(1)
    results=[]
    for target in np.asarray(points):
        match=np.flatnonzero(((lo<=target)&(target<=hi)).all(1))
        choices=[]
        for i in match:
            a,b,c=uv[i]
            mat=np.stack([a-c,b-c],1)
            if abs(np.linalg.det(mat))<1.e-10:continue
            u,v=np.linalg.solve(mat,target-c)
            if u<0 or v<0 or u+v>1:continue
            k=3*i
            weights=np.array([u,v,1.-u-v])/(d-world[k:k+3,2])
            weights/=weights.sum()
            z=weights@world[k:k+3,2]
            vertex=weights@data[k:k+3]
            normal=vertex[3:6]
            normal/=np.linalg.norm(normal)
            choices.append((z,k,vertex[:3],normal,int(round(vertex[8]))))
        best=max(choices,key=lambda t:t[0]) if choices else None
        if not best:results.append(None);continue
        z,k,q,n,mat=best
        results.append(dict(point=target.tolist(),where=q.tolist(),normal=n.tolist(),mat=mat,depth=float(d-z)))
    return results

def camera():
    film=Film.__new__(Film)
    film.env=np.load(HERE/'levels.npy')
    return film

def location(film,frame,u,v):
    # The same projection and deformation as the 3D band, including
    # the last part of the closing movement from a sheet to a loop.
    t=frame/60.;b=t/BEAT
    pulse,bass,harm=film.mood(t)
    now=.14+(b-59.59)*.287
    wrap=ease(b,70.01,71.98)
    if b<72.:h,d=zoom(5.72,11.45,wrap),16.+2.*wrap
    else:h,d,*_=closing(b)
    lane=v*2.-1.
    angle=2.*pi*(u+.25)
    arc=.32*np.sin(angle*3.+t*.82)+.11*np.sin(angle*7.-t*1.41)
    rad=(1.74+.45*lane+.038*np.sin(12.*lane+t)+arc+.02*np.sin(17.*angle-t*2.7+lane*1.7)
            +.31*np.cos(2.*angle+t*1.7+lane*1.53))*(1.+pulse*.075)
    z=lane*.69-.67*np.cos(angle*2.-t*.77+lane/harm)+.2*np.sin(3.*angle+t*1.4+lane)
    vtx=np.stack([np.cos(angle)*rad,np.sin(angle)*rad,z],axis=-1).reshape(-1,3)
    scale=1.28
    m=T(0.,-.2*scale,-(d+2.1)*scale)@R(36.,17.,11.)@S(2.07*scale)
    ring=vtx@m[:3,:3].T+m[:3,3]
    x=(u-.5)*16.
    a=(.981+.17*bass)*np.sin(x*.83+now*2.09+lane*1.25)
    a+=.51*np.sin(x*1.34-now*1.57-lane*.71)+.11*harm*np.sin(x*2.82+lane*3.1+now)
    y=.51*(a+.16*lane+.055*np.sin(lane*13.+now*2.6+x*.8))
    z=lane*1.67+1.49*np.cos(x*.62+now*.77+lane*1.16)
    q=np.stack([x,y,z],axis=-1).reshape(-1,3)
    m=T(.0,-1.59-.21*wrap,-d-2.52)@R(13.,2.,-3.)
    band=q@m[:3,:3].T+m[:3,3]
    lift=sin(pi*wrap)
    band[:,1]+=lift*(3.25*(2.*u-1.)**2-.31)
    band[:,2]-=lift*.41
    p=band*(1.-wrap)+ring*wrap
    screen=p[:,:2]*(d*540./h)/(-p[:,2:])
    return screen*np.array([1.,-1.])+[480,270]
def solve(film,frame,target,initial):
    from scipy.optimize import least_squares
    def objective(q):
        return location(film,frame,*q)[0]-target
    res=least_squares(objective,initial,bounds=([.04,.025],[.94,.97]),diff_step=.0001)
    return res.x,np.linalg.norm(res.fun)
def extract():
    goals=[('lacquer',2,[(585,431),(577,438),(567,446),(553,455),(535,461),(513,464),(488,465),(460,464),(428,462),(394,458),(366,452)]),
           ('hinge',2,[(543,334),(532,331),(521,329),(510,327),(500,324),(490,323),(480,321),(465,318),(452,315),(441,313),(430,311)]),
           ('lid',3,[(562,244),(549,240),(537,238),(518,234),(499,230),(481,227),(464,224),(447,221),(427,217),(412,214)]),
           ('base',2,[(317,396),(321,410),(326,425),(335,442),(346,453),(362,460),(380,464),(414,468),(443,469),(482,473)])]
    film=camera()
    guesses=[(.58,.884),(.60,.48),(.75,.06),(.3,.84)]
    values={}
    for (name,part,points),guess in zip(goals,guesses):
        hits=trace(points,part)
        params,dist=solve(film,CUT,points[0],guess)
        print(name,'target',points[0],'address',np.round(params,6),'error',round(dist,3))
        for q in hits:
            if not q:print('outside');continue
            print(q['point'],q['mat'],np.round(q['where'],3),np.round(q['normal'],3))
        values[name]=dict(part=part,address=params.tolist(),error=float(dist),hits=hits)
    path=HERE/'glint-a'/'surface.json'
    path.write_text(json.dumps(values,indent=2),'utf8')
if __name__=='__main__':extract()
