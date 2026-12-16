"""Dry mechanical fit against the triangulated Apple charging surfaces.

The broad phase uses a centroid tree. The signed distance uses the closest
point on candidate triangles and the interpolated authored normal. This
screens for likely interference with the exposed shell. It is not a CAD
certificate, as the public presentation model has open seams and thin walls.
"""
from cut import *
from scipy.spatial import cKDTree
import argparse,json

def dot(a,b):return np.sum(a*b,axis=-1)
def clamp(a):return np.clip(a,.0,1.)
def area(t):
    x=t[:,:,:3]
    return np.linalg.norm(np.cross(x[:,1]-x[:,0],x[:,2]-x[:,0]),axis=-1)*.5

class Surface:
    def __init__(self,a):
        t=a[a[:,8]==16].reshape(-1,3,9)
        t=t[area(t)>1.e-10]
        self.lo=np.min(t[:,:,:3],axis=(0,1))-.028
        self.hi=np.max(t[:,:,:3],axis=(0,1))+.028
        self.t=t[:,:,:6]
        self.tree=cKDTree(self.t[:,:,:3].mean(axis=1))

    def signed(self,points,count=12):
        inside=np.all((points>=self.lo)&(points<=self.hi),axis=-1)
        p=points[inside]
        dists=np.full(len(points),.173,'f4')
        if not len(p):return dists
        near,k=self.tree.query(p,count,workers=1)
        mask=near[:,0]<.24
        tri=self.t[k[mask]]
        q=p[mask,None,:]
        if not len(q):return dists
        a,b,c=tri[:,:,0,:3],tri[:,:,1,:3],tri[:,:,2,:3]
        ab,ac,ad=b-a,c-a,q-a
        g=dot(ab,ab);h=dot(ab,ac);i=dot(ac,ac)
        j=dot(ad,ab);l=dot(ad,ac)
        den=np.maximum(g*i-h*h,1.e-22)
        u=(i*j-h*l)/den
        v=(g*l-h*j)/den
        projection=a+ab*u[:,:,None]+ac*v[:,:,None]
        diff=q-projection
        depth2=dot(diff,diff)
        depth2[(u<0.)|(v<0.)|(u+v>1.)]=1.e3
        # Three segments remain for a point outside the projected triangle.
        for start,end,pair in [(a,b,0),(a,c,1),(b,c,2)]:
            dx=end-start
            t=clamp(dot(dx,q-start)/np.maximum(1.e-15,dot(dx,dx)))
            r=q-start-dx*t[:,:,None]
            cost=dot(r,r)
            use=cost<depth2
            diff[use]=r[use];depth2[use]=cost[use]
            if pair==0:u[use]=t[use];v[use]=.0
            elif pair==1:u[use]=.0;v[use]=t[use]
            else:u[use]=1.-t[use];v[use]=t[use]
        # A hard edge can present two equally close faces. A tangent normal
        # cannot assign the sign for a point deep in a round channel.
        # In a narrow band around the closest triangle, weight the distance
        # projections by their normal alignment to the sample.
        normal=tri[:,:,:,3:]
        r=u[:,:,None];s=v[:,:,None]
        n=normal[:,:,0]*(1.-r-s)+normal[:,:,1]*r+normal[:,:,2]*s
        projected=dot(n,diff)/np.sqrt(np.maximum(1.e-12,dot(n,n)))
        near=depth2.min(1,keepdims=True)
        weight=(projected**2/np.maximum(depth2,1.e-14))**3
        weight*=np.exp(-(depth2-near)/(.023*near+.00000036))
        ds=np.sum(weight*projected,axis=1)/np.maximum(.00001,weight.sum(1))
        dists[np.flatnonzero(inside)[mask]]=ds
        return dists

def sample(a,count):
    rng=np.random.default_rng(42)
    a=a[np.isin(a[:,8],[1,2,3,5,6,7,8])].reshape(-1,3,9)
    weight=area(a)
    k=rng.choice(len(a),size=count,p=weight/weight.sum())
    q=a[k]
    w=rng.dirichlet(np.ones(3),count)
    p=np.sum(q[:,:,:3]*w[:,:,None],axis=1).astype('f4')
    return p,q[:,0,8].astype(int)

def run(args):
    with np.load(ASSETS/'airpods.npz') as data:
        points,material=sample(data['part1'],args.points)
        body=Surface(data['part2'])
        lid=Surface(data['part3'])
    def test(target,m):
        p=points@m[:3,:3].T+m[:3,3]
        a=target.signed(p,args.faces)
        low=int(a.argmin())
        return dict(mm=round(10.*float(a[low]),4),below_01_mm=int((a<-.01).sum()),below_025_mm=int((a<-.025).sum()),
                    closest=p[low].round(5).tolist(),material=int(material[low]))
    results=[]
    for slide in [.86,.64,.53,.42,.33,.23,.17,.13,.09,.06,.04,.021,.01,.004,.0]:
        budget(HERE)
        mat=approach(1,slide)
        result=dict(slide=slide,body=test(body,mat),lid=test(lid,mat))
        print(slide,'body',result['body']['mm'],result['body']['below_01_mm'],result['body']['material'],
              'lid',result['lid']['mm'],result['lid']['below_01_mm'],flush=True)
        results.append(result)
    for closing in [.14,.27,.39,.5,.61,.73,.81,.9,.95,.98,.994,1.]:
        budget(HERE)
        mat=np.linalg.inv(case(T(),1.-closing)[3])@approach(1,.0)
        record=dict(closed=closing,lid=test(lid,mat))
        print(closing,'lid',record['lid']['mm'],record['lid']['below_01_mm'],record['lid']['material'],flush=True)
        results.append(record)
    if args.out:
        (HERE/args.out).write_text(json.dumps(dict(samples=args.points,faces=args.faces,metrics=results),indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--points',type=int,default=1440)
    p.add_argument('--faces',type=int,default=12)
    p.add_argument('--out')
    run(p.parse_args())
