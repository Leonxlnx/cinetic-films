"""Project the actual outlined type, using the same poses as the animation."""
from pathlib import Path
import math,sys,subprocess
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
from cut import *
import json

class Probe(Press):
    def __init__(self):
        self.w=1920;self.h=1080;self.high=False
        self.solid=Print(None,1.,1.,None);self.registry={}
        self.start()
    def cam(self,x=0.,y=0.,z=0.,span=1920,rx=0.,ry=0.,rz=0.,focus=0.,aperture=.85,focal=1.8,**kw):
        self.view=(v(x,y,z),mat(rx,ry,rz),span,span*focal)
    def plate(self,key,w,h,draw,scale=1.,refresh=False):
        if key not in self.registry:self.registry[key]=Print(key,w,h,None)
        return self.registry[key]
    def project(self,p):
        c,r,span,d=self.view
        view=(p-c)@r
        return view[:,:2]*(1920./span)*d/(d-view[:,2:3])+v(960.,540.)
    def mesh(self,points,plate=None,color=W,o=1.,**kw):
        if not plate or o<.28:return
        key=plate.name
        if not isinstance(key,tuple) or key[0]!='letter':return
        _,txt0,size,face,col,tracking=key
        if size<45:return
        bounds,width,em=shape(txt0,face,tracking)
        b=bounds.computeTightBounds()
        x=np.array([b.left(),b.right(),b.left(),b.right()])*(size/em)+size*.225
        y=np.array([b.top(),b.top(),b.bottom(),b.bottom()])*(size/em)+plate.h*.5+size*.349
        near=points[0,0]
        u=(points[0,1]-near)*x[:,None]/plate.w
        v0=(points[1,0]-near)*y[:,None]/plate.h
        screen=self.project(xf3(near+u+v0,self.M))
        low=screen.min(axis=0);high=screen.max(axis=0)
        self.ops.append((txt0,*[float(p) for p in (low[0],low[1],1920-high[0],1080-high[1])]))

def audit():
    s=Probe();reports=[]
    for name,start,stop in [('draw',2.17,5.),('fly',6.65,10.56),('both',12.15,14.68),('two',39.02,42.66),('four',42.71,45.46),('answer',69.,73.54),('logo',77.11,82.8)]:
        records=[]
        for i in range(number(start),number(stop)):
            if i%50==0:guard.budget(D)
            b=beat(i/60)
            s.start();film(s,b)
            records.extend((i,b,*op) for op in s.ops)
        limits=[]
        for side in range(3,7):
            rec=min(records,key=lambda q:q[side])
            limits.append(dict(frame=rec[0],beat=round(rec[1],3),glyph=rec[2],pixels=round(rec[side],1)))
        print(name,[(a['pixels'],a['glyph'],a['frame']) for a in limits],flush=True)
        reports.append(dict(shot=name,left=limits[0],top=limits[1],right=limits[2],bottom=limits[3]))
    (D/'prev'/'type-trim.json').write_text(json.dumps(reports,indent=2),'utf8')
if __name__=='__main__':audit()
