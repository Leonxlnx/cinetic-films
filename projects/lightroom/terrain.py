"""Calibrate the telephoto plate against the 30 m Copernicus surface.

Coordinates in the local model are metres east, metres above datum, metres
south. A fitted telephoto camera gives the relief depth. The actual photo
provides the fine rock silhouette and small-scale displacement.
"""
from pathlib import Path
import sys,json,time
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from scipy.ndimage import gaussian_filter1d,gaussian_filter
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import numpy as np
from PIL import Image,ImageDraw
import cv2 as cv
cv.setNumThreads(1)
ASSET=ROOT/'source'
SCRATCH=ROOT/'research'
CACHE=ROOT/'cache'
CACHE.mkdir(exist_ok=True)
W,H=1280,853
def matte(pic):
    h,w=pic.shape[:2]
    # The plate has a cloudless upper sky. Estimate its gradient on a clear
    # vertical column and keep the first stable change along each ray.
    sample=cv.resize(pic[:,int(.062*w):int(.113*w)],(1,h),interpolation=cv.INTER_AREA)
    bg=gaussian_filter1d(sample.astype('f4'),7.,axis=0)
    sky=np.empty((h,w),'u1')
    for j in range(0,h,64):
        q=pic[j:j+64].astype('f4')
        b,g,r=np.moveaxis(q,-1,0)
        err=np.sqrt(np.sum((q-bg[j:j+64])**2,axis=-1))
        sky[j:j+64]=((err<29.)&(r<.452*b)&(b>81)).astype('u1')
    sky=cv.morphologyEx(sky,cv.MORPH_CLOSE,np.ones((3,3),'u1'))
    gate=np.clip(np.argmax(1-sky,axis=0),int(h*.091),int(h*.837))
    return gate
def dem():
    src=np.array(Image.open(ASSET/'snow.tif'),'f4')
    r,c=np.mgrid[0:175,2250:2494]
    x=(c-.65854*3600.)*21.49
    z=(r-.0236*3600.)*30.88
    # The radar grid misses the last metres of the sharp ridge. Restore
    # the needle above the measured shoulder, then fit with that feature.
    alt=src[r,c].astype('f8')
    peak=245.*np.exp(-.5*((x/93.)**2+(z/90.)**2))
    alt+=peak
    return np.stack((x,alt,z),-1)
def matrix(params):
    az,pitch,d,ax,ay=params
    y,p=np.radians([az,pitch])
    right=np.array([-np.cos(y),0.,-np.sin(y)])
    forward=np.array([-np.sin(y)*np.cos(p),np.sin(p),np.cos(y)*np.cos(p)])
    up=np.cross(right,forward)
    f=W*157./36.
    cam=np.stack([f*right+ax*forward,-f*up+ay*forward,forward])
    t=[ax*d,ay*d,d]-cam@np.array([0.,4478.,0.])
    return np.c_[cam,t]
def project(model,params):
    m=matrix(params)
    p=model@m[:,:3].T+m[:,3]
    p[...,:2]/=p[...,2:]
    return p
def signature(q):
    ok=(q[:,0]>=-8)&(q[:,0]<W+8)&(q[:,1]<700.)
    pts=q[ok,:2]
    x0=(pts[:,0]+8)//6
    y=np.full(217,1000.)
    np.minimum.at(y,x0.astype(int),pts[:,1])
    good=y<999
    u=6*np.flatnonzero(good)-5.
    return np.c_[u,y[good]]
def solve(model,curve):
    points=model[model[:,:,1]>3000.]
    obs=np.c_[np.arange(385.,1104.,5.),curve[385:1104:5]]
    def loss(a):
        u=signature(project(points,a))
        error=cKDTree(u).query(obs,k=1)[0]
        return np.sqrt(np.mean(np.minimum(error,75.)**2))
    trial=[]
    for az in np.arange(22.,71.,4.):
        budget(ROOT)
        for d in np.arange(7400.,11500.,500.):
            for cx in [720.,750.,780.]:
                q=[az,16.,d,cx,94.]
                trial.append((loss(q),q))
    score,q=min(trial)
    print('Initial',score,q,flush=True)
    for it in range(6):
        xyz=project(points,q)
        edge=signature(xyz)
        ridge=cKDTree(xyz[:,:2]).query(edge)[1]
        near=cKDTree(edge).query(obs)[1]
        sample=points[ridge[near]]
        def objective(a):
            p=project(sample,a)[:,:2]-obs
            constraints=(a-np.array([43.,15.,9200.,736.,102.]))/[4.,.23,200.,.48,.42]
            return np.r_[p.ravel(),constraints]
        q=least_squares(objective,q,loss='soft_l1',f_scale=12.,bounds=([10.,8.,6000.,670.,50.],[86.,23.,13500.,810.,155.])).x
    print('Final',loss(q),q,flush=True)
    return list(q)
def info(img,curve,pts):
    for x in range(W):
        y=int(curve[x]); img[y-1:y+1,x]=(38,242,86)
    for a,b,*_ in pts.reshape(-1,3):
        x,y=int(a),int(b)
        if x>0 and x<W and y>0 and y<H:img[y,x]=(195,53,240)
    edge=signature(pts.reshape(-1,3))
    for a,b in edge:cv.circle(img,(round(a),round(b)),2,(24,95,250),-1,cv.LINE_AA)
    cv.imwrite(str(SCRATCH/'fit.jpg'),img,[cv.IMWRITE_JPEG_QUALITY,96])
def main():
    pic=cv.imread(str(ASSET/'sun.jpg'))
    curve=matte(pic)
    x=np.arange(W)
    curve=np.interp((x+.5)*pic.shape[1]/W-.5,np.arange(pic.shape[1]),curve)*H/pic.shape[0]
    print('skyline:',curve[::64].round(),flush=True)
    shape=dem()
    q=solve(shape,curve)
    info(cv.resize(pic,(W,H),interpolation=cv.INTER_AREA),curve,project(shape,q))
    (CACHE/'camera.json').write_text(json.dumps(q,indent=2),'utf8')
if __name__=='__main__':main()
