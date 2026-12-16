"""Convert the official public AirPods Pro 3 Quick Look scene for the independent rendering."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from guard import gentle,budget
gentle()
import numpy as np
from pxr import Usd, UsdGeom, UsdShade
import hashlib

BASE=Path(__file__).resolve().parents[1]
MODEL=BASE/'assets/airpods-pro.usdz'
PRIVATE=Path(__file__).resolve().parent/'source'
if (PRIVATE/'airpods-pro.usdz').exists():MODEL=PRIVATE/'airpods-pro.usdz'


def smooth(tris):
    # Evaluate a cubic point-normal patch on the three edges. Interpolate the original UVs.
    a,b,c=[tris[:,i] for i in range(3)]
    def mid(x,y):
        m=(x+y)*.5
        v=y[:,:3]-x[:,:3]
        p,q=x[:,3:6],y[:,3:6]
        def dot(a,b):return np.sum(a*b,1,keepdims=True)
        s=np.clip((dot(p,q)-.45)*2.5,0,1)*np.clip(1.-(dot(v,v)-.045)*8.,0,1)
        m[:,:3]+=(q*dot(v,q)-p*dot(v,p))*.125*s
        m[:,3:6]/=np.maximum(.001,np.linalg.norm(m[:,3:6],axis=1,keepdims=True))
        return m
    d,e,f=mid(a,b),mid(b,c),mid(c,a)
    return np.stack((a,d,f,b,e,d,c,f,e,d,e,f),axis=1).reshape(-1,3,tris.shape[-1])


def build():
    scene=Usd.Stage.Open(str(MODEL))
    xf=UsdGeom.XformCache()
    obj=[p for p in scene.Traverse() if p.IsA(UsdGeom.Mesh)]
    mats=[p for p in scene.Traverse() if p.IsA(UsdShade.Material)]
    assert len(obj)==55 and len(mats)==18
    groups=[[],[],[],[]]
    for i,p in enumerate(obj):
        group=0 if i<16 else 1 if i<32 else 2 if i<50 else 3
        mesh=UsdGeom.Mesh(p)
        pts=np.asarray(mesh.GetPointsAttr().Get(),np.float64)
        ind=np.asarray(mesh.GetFaceVertexIndicesAttr().Get(),np.int32)
        n=np.asarray(mesh.GetFaceVertexCountsAttr().Get(),np.int32)
        m=np.asarray(xf.GetLocalToWorldTransform(p))
        pos=(pts@m[:3,:3]+m[3,:3])[ind]
        prim=UsdGeom.PrimvarsAPI(p)
        normal=prim.GetPrimvar('normals')
        ns=np.asarray(normal.ComputeFlattened() if normal else mesh.GetNormalsAttr().Get())@np.linalg.inv(m[:3,:3]).T
        ns=ns/np.maximum(np.linalg.norm(ns,axis=1,keepdims=True),.00001)
        uv=np.asarray(prim.GetPrimvar('st').ComputeFlattened())
        uv=np.c_[uv[:,0],1.-uv[:,1]]
        mat=mats.index(UsdShade.MaterialBindingAPI(p).ComputeBoundMaterial()[0].GetPrim())
        points=np.c_[pos,ns,uv,np.full((len(ind),1),mat)].astype('f4')
        start=np.cumsum(n)-n
        t=np.concatenate([np.stack([start,start+j,start+j+1],axis=1)[n>j+1] for j in range(1,n.max()-1)])
        tris=points[t]
        if mat in (0,1,2,3,5,6,7,10,12,15,16):tris=smooth(tris)
        groups[group].append(tris.reshape(-1,9))
    out={}
    for i,g in enumerate(groups):
        q=np.ascontiguousarray(np.concatenate(g,axis=0),dtype='f4')
        out['part'+str(i)]=q
        x=q[:,:3]
        print(i, len(x)//3,'triangles',np.round(x.min(axis=0),2),np.round(x.max(axis=0),2))
    out['sha']=np.array(hashlib.sha256(MODEL.read_bytes()).hexdigest())
    PRIVATE.mkdir(exist_ok=True)
    np.savez(PRIVATE/'airpods.npz',**out)


if __name__=='__main__':build()
