"""Check hard handoffs and adjacent native detail, including moving fibre texture.

Run after native_pass.py. All crop coordinates refer to the 1920x1080 gate.
For texture, project the same material sites into two adjacent decoded frames.
Compare high-pass luma contrast at their projected locations to a stationary
screen-space comparison. Ignore the seam, grazing surfaces and silhouettes.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from board import frames
from segments import inspect
from render import Stage
import court,rally,volley,prototype,poster,edit
import json,csv,subprocess as sp

class Blank:
    def __getattr__(self,key):
        return lambda *a,**kw:None

class Probe:
    c=fg=Blank()
    ball=Stage.ball
    def paper(self,*a):pass
    def trace(self,i):
        self.center=i/(B*FPS);self.ground=None;self.balls=[]
        edit.frame(self,self.center)
        return self.balls[0] if self.balls else None

none=lambda *a,**kw:None
for menu in (court,rally,volley,prototype,poster):
    for name in ('chalk','cursor','cloth','graphic','layer','box','rr','disk','txt','shade','oval','lockup',
                 'rail','toolbar','panel','connection','interaction'):
        if hasattr(menu,name):setattr(menu,name,none)
volley.Pose.shade=none
g=Probe()
q=np.arange(40960)+.5
x=2.*q/len(q)-1.
r=np.sqrt(1.-x*x)
theta=2.*pi*q/((sqrt(5.)+1.)*.5)
field=np.stack((r*np.cos(theta),x,r*np.sin(theta)),axis=-1)
u=x/(2.*sqrt(.86*.14))
far=np.abs(.44*u+4.*.14*.14*u**3-field[:,0]**2+field[:,2]**2)>.19
field=field[far]

def projection(a,sites=field):
    p=sites@mat(a.ax,a.ay,a.az).T
    up=np.asarray(a.up)
    h=a.squash
    dent=.34*max(0.,1.-h)*(1.-ramp(a.lift,0.,.13))
    rise=h+dent
    cap=2.*dent/rise
    fill=1.-.75*cap*cap*(1.-cap/3.)
    sx=1./sqrt(rise*fill)
    along=np.sum(p*up,axis=1,keepdims=True)
    normal=p/sx+(1./rise-1./sx)*along*up
    p=sx*p+((rise-sx)*along-dent)*up
    dot=np.sum((np.array((0.,0.,a.lens))-p)*normal,axis=1)
    q=p[:,:2]*(sqrt(a.lens*a.lens-1.)/(a.lens-p[:,2:]))*np.array((a.rx,a.ry))
    if a.pitch:
        angle=radians(a.pitch)
        q=q@np.array(((cos(angle),sin(angle)),(-sin(angle),cos(angle))))
    xy=np.array((a.x,a.y))+q
    go=(dot>.20*a.lens)&(xy[:,0]>14)&(xy[:,0]<1906)&(xy[:,1]>14)&(xy[:,1]<1066)
    return xy,go

def hp(gray,points,span=8):
    xy=(points-.5).astype('f').reshape(-1,1,2)
    def sample(x,y):
        m=xy+np.array((x,y),np.float32)
        return cv.remap(gray,m,None,cv.INTER_LINEAR).ravel().astype('f')
    value=sample(0,0)-.25*(sample(span,0)+sample(-span,0)+sample(0,span)+sample(0,-span))
    return np.clip(value,-23.,23.)

def compare(prev,next_):
    i,u,mask,old=prev
    j,v,inside,new=next_
    good=mask&inside
    if good.sum()<16:return
    xy=u[good];pq=v[good]
    d=np.linalg.norm(xy-pq,axis=1)
    z=d>2.
    if z.sum()<16:return
    aa=hp(old,xy[z]);ab=hp(new,pq[z]);ac=hp(new,xy[z])
    if min(aa.std(),ab.std(),ac.std())<.05:return
    r=np.corrcoef((aa,ab,ac))[0]
    fine=float(np.mean(np.abs(hp(new,pq[z],2))))
    coarse=float(np.mean(np.abs(ab)))
    return int(j),round(float(np.median(d)),2),int(z.sum()),round(float(r[1]),4),round(float(r[2]),4),round(fine,4),round(coarse,4)

def details(path,samples,groups,probe):
    assert inspect(path,1920,60)==len(samples)
    w=322;h=202;gap=5
    sheets={name:np.full((len(cuts)*(h+gap)-gap,4*(w+gap)-gap,3),23,np.uint8) for name,cuts in groups.items()}
    crop={}
    for name,cuts in groups.items():
        for i,(start,x,y) in enumerate(cuts):
            for j in range(4):crop.setdefault(start+j,[]).append((name,i,j,x,y))
    wanted=sorted(samples.index(f) for f in set(crop).union(probe))
    last=None
    rows=[]
    for f,im in frames(path,wanted,1920):
        i=samples[f]
        for name,row,col,x,y in crop.get(i,[]):
            u,v=col*(w+gap),row*(h+gap)
            cx=min(1920-w//2,max(w//2,x));cy=min(1080-h//2,max(h//2,y))
            sheets[name][v:v+h,u:u+w]=im[cy-h//2:cy+h//2,cx-w//2:cx+w//2]
        if i not in probe:continue
        sphere=g.trace(i)
        if sphere is None:continue
        frame=(i,*projection(sphere),cv.cvtColor(im,cv.COLOR_RGB2GRAY))
        if last is not None and last[0]+1==i:
            row=compare(last,frame)
            if row:rows.append(row)
        last=frame
    for name,im in sheets.items():
        if not cv.imwrite(str(path.parent/(name+'.png')),im[:,:,::-1],[cv.IMWRITE_PNG_COMPRESSION,1]):raise IOError(name)
    return rows

def study(out):
    samples=json.loads((out/'bursts.json').read_text())
    rows=details(out/'handoff.mp4',list(range(1170,1584)),{
        'tape':[(1183,1024,572),(1348,961,548),(1410,1094,580),(1415,729,710)],
        'line-call':[(1474,644,979),(1478,629,101),(1519,982,941),(1523,747,896),(1573,1436,267)]},
        { *range(1344,1356),*range(1409,1419),*range(1517,1526),*range(1573,1577)})
    rows+=details(out/'bursts.mp4',samples,{
        'interface':[(212,554,845),(282,1240,443),(818,995,547),(1029,1002,464),(1631,1540,930)],
        'mark':[(2097,928,547),(2443,776,811),(2468,1097,441),(2491,1089,807)]},set(range(2093,2107)))
    with (out/'track.csv').open('w',newline='') as fp:
        wr=csv.writer(fp);wr.writerow(['frame','median_motion_px','visible_sites','tracked_correlation','stationary_correlation','mean_detail_2px','mean_detail_8px'])
        wr.writerows(rows)
    for start,stop in [(1344,1357),(1409,1419),(1517,1526),(1573,1577),(2093,2107)]:
        grp=np.asarray([r for r in rows if start<=r[0]<stop])
        if len(grp):print(start,'medians',np.round(np.median(grp[:,1:],axis=0),3).tolist(),flush=True)
if __name__=='__main__':study(S/sys.argv[1])
