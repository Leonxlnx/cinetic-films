"""Trace selected pixels of the aperture through the real lid and recess."""
from cut import *
import json

def view(tri,pose,d,h):
    p=tri[:,:3]@pose[:3,:3].T+pose[:3,3]
    screen=(p[:,:2]*(d*1080./h)/(d-p[:,2:]))*np.array([1.,-1.])+[960.,540.]
    return screen.reshape(-1,3,2),1./(d-p[:,2].reshape(-1,3))
def trace(x,y,projection,invdepth,data):
    nearest=.0
    chosen=None
    for part in projection:
        screen=projection[part]
        hit=(screen.min(1)<=[x,y]).all(1)&(screen.max(1)>=[x,y]).all(1)
        if not hit.any():continue
        samples=np.flatnonzero(hit)
        tri=screen[hit]
        z=invdepth[part][hit]
        uv=tri[:,:2,:]-tri[:,2:3,:]
        b=np.array([x,y])-tri[:,2]
        cross=lambda a,b:a[:,0]*b[:,1]-a[:,1]*b[:,0]
        area=cross(uv[:,0],uv[:,1])
        area[abs(area)<1.e-9]=1.e-9
        r=cross(b,uv[:,1])/area
        s=cross(uv[:,0],b)/area
        weights=np.column_stack([r,s,1.-r-s])
        active=(weights>=0.).all(1)
        if not active.any():continue
        inverse=(weights*z).sum(1)*active
        k=inverse.argmax()
        if inverse[k]<=nearest:continue
        nearest=inverse[k]
        tint=weights[k]*z[k]/nearest
        row=data[part].reshape(-1,3,9)[samples[k]]
        p=tint@row
        chosen=dict(part=part,material=int(round(p[8])),point=p[:3].round(5).tolist(),normal=p[3:6].round(5).tolist())
    return chosen
def test(folder):
    with np.load(ASSETS/'airpods.npz') as data:
        model=[data[f'part{i}'] for i in range(4)]
    values=[]
    samples={2402:[(943,417),(936,432)],2403:[(942,423),(930,431)],2404:[(935,431),(971,431),(960,431),(935,432),(935,428)]}
    for k,pixels in samples.items():
        budget(HERE)
        h,d,m,*_=closing(k/60./BEAT)
        projection={};invdepth={}
        for i in m:
            projection[i],invdepth[i]=view(model[i],m[i],d,h)
        for x,y in pixels:
            source=trace(x+.5,y+.5,projection,invdepth,model)
            if source is None:continue
            local=np.linalg.inv(m[2])@m[source['part']]
            source.update(body=point(local,source['point']).round(5).tolist(),
                          orientation=(local[:3,:3]@source['normal']).round(4).tolist(),xy=[x,y],frame=k)
            print(k,x,y,source['part'],source['material'],np.round(source['body'],4),source['orientation'],flush=True)
            values.append(source)
    (folder/'ray.json').write_text(json.dumps(values,indent=2),'utf8')
if __name__=='__main__':test(HERE/'dock-g')
