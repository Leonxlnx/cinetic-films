"""Check the sung loop against a conservative rear projection of all parts.

The ring's projected coordinates are invariant under a common radial
factor. Use the far side of the solid objects plus a one-cell margin
as a depth target, then confirm the result in the native render.
"""
from cut import *
import json,cv2 as cv
cv.setNumThreads(2)

def ring(b,pulse,harm,lane,angle):
    t=b*BEAT
    now=.14+(b-59.59)*.287
    arc=.32*np.sin(angle*3.+t*.82)+.11*np.sin(angle*7.-t*1.41)
    rad=(1.74+.45*lane+.038*np.sin(12.*lane+t)+arc+.02*np.sin(17.*angle-t*2.7+lane*1.7)
            +.31*np.cos(2.*angle+t*1.7+lane*1.53))*(1.+pulse*.075)
    z=lane*.69-.67*np.cos(angle*2.-t*.77+lane/harm)+.2*np.sin(3.*angle+t*1.4+lane)
    v=np.stack([np.cos(angle)*rad,np.sin(angle)*rad,z],axis=-1).reshape(-1,3)
    matrix=T(.0,-.2,-2.1)@R(36.,17.,11.)@S(2.07)
    return v@matrix[:3,:3].T+matrix[:3,3]

def locations(p,h,d):
    ext=(72,128)
    xy=p[:,:2]*(d*ext[0]/h)/(d-p[:,2:]) + np.array(ext[::-1])*.5
    x,y=np.floor(xy).astype(np.int32).T
    return np.clip(y,0,ext[0]-1)*ext[1]+np.clip(x,0,ext[1]-1)

def run(folder):
    with np.load(ASSETS/'airpods.npz') as data:
        points=[np.ascontiguousarray(data[f'part{i}'][::43,:3]) for i in range(4)]
    camera=Film.__new__(Film)
    camera.env=np.load(HERE/'levels.npy')
    lane=np.arange(-145,146,4,dtype='f4')[:,None]/146.
    phi=np.arange(210,dtype='f4')[None,:]*2.*pi/210.+.5*pi
    records=[]
    for k in range(2216,2370):
        budget(HERE)
        b=k/60./BEAT
        h,d,m,*_=closing(b)
        p,bass,harm=camera.mood(k/60.)
        band=ring(b,p,harm,lane,phi)
        mask=locations(band,h,d)
        depths=np.zeros(72*128,'f4')
        for part,pose in m.items():
            pos=points[part]@pose[:3,:3].T+pose[:3,3]
            q=locations(pos,h,d)
            np.maximum.at(depths,q,d-pos[:,2])
        rear=cv.dilate(depths.reshape(72,128),np.ones((3,3),'u1')).ravel()[mask]
        req=(rear+.035)/np.maximum(.1,d-band[:,2])
        record=dict(frame=k,minimum_scale=round(float(req.max()),4),initial_inside=int((req>1.).sum()),current_inside=int((req>1.28).sum()))
        records.append(record)
    print('Maximum factor',max(records,key=lambda e:e['minimum_scale']),flush=True)
    print('Intersections by frame',sum(r['initial_inside']>0 for r in records),sum(r['current_inside']>0 for r in records),flush=True)
    (folder/'projection-depth.json').write_text(json.dumps(records,indent=2),'utf8')
if __name__=='__main__':run(HERE/'dock-g')
