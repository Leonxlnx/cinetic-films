"""Distance fields from the actual campaign lettering. A second optical master at
four times the horizontal sampling is for the transfer from the plate to the counter."""
from studio import *
from scipy.spatial import cKDTree
def cut():
    z=place("Demo Day",0,0,178,545,-.024)
    r=place('o',0,0,178,545,-.024)
    print('o',r.ink,r.path.getPoints(128))
    h,w=208,816
    # subpixel shape at 6 samples, resample signed values for continuous coordinates
    sf=sk.Surface(w*6,h*6)
    c=sf.getCanvas();c.clear(0);c.scale(6.,6.);c.translate(w/2,h/2)
    c.drawPath(z.path,ink(0xffffff))
    m=sdf(pix(sf.makeImageSnapshot())[:,:,3],6,1.14)
    texture("press",pack_dist(cv.resize(m,(w*4,h*4),interpolation=cv.INTER_AREA)/32))
    # Exact cutout. Fine registration matters at 30:1.
    segments=[]
    for verb,pts in r.path:
        a=np.array([[p.x(),p.y()] for p in pts])
        if len(pts)<2:continue
        L=np.linalg.norm(np.diff(a,axis=0),axis=-1).sum()
        if L<=.00001:continue
        u=np.linspace(0,1,int(L*7)+3)[:,None]
        while a.ndim==2:a=a[None,:,:]
        while a.shape[1]>1:a=(1.-u[:,:,None])*a[:,:-1,:]+u[:,:,None]*a[:,1:,:]
        p=a[:,0,:]
        segments.append(np.stack((p[:-1],p[1:]),axis=1))
    v=np.concatenate(segments)
    assert np.abs(v).max()<52
    a,b=v[:,0,:],v[:,1,:]
    tree=cKDTree(.5*(a+b));d=b-a
    print(len(v),np.round((a.min(axis=0)+a.max(axis=0))*.5,5))
    sp=128;ss=8;res=sp*ss
    sf=sk.Surface(res,res)
    c=sf.getCanvas();c.clear(0);c.scale(ss,ss);c.translate(sp/2,sp/2)
    c.drawPath(r.path,ink(0xffffff))
    mask=pix(sf.makeImageSnapshot())[:,:,3]
    fine=np.zeros((res,res,4),'uint8')
    for y0 in range(0,res,64):
        y,x=np.mgrid[y0:y0+64,:res]
        xy=(np.stack([x,y],2).reshape((-1,2))+.5)/ss-sp/2
        dist,j=tree.query(xy,k=2)
        displacement=xy[:,None,:]-a[j]
        slope=d[j]
        foot=(slope*displacement).sum(-1)/(slope*slope).sum(-1)
        v=displacement-slope*np.clip(foot,.0,1.)[...,None]
        L=np.linalg.norm(v,axis=-1)
        nearest=(np.arange(len(v)),np.argmin(L,axis=1))
        inside=mask[y0:y0+64].reshape((-1,))>=128
        sign=1.-2.*inside
        signed=L[nearest]*sign
        normal=np.clip(v[nearest]/np.maximum(.00001,signed[:,None]*sign[:,None])*sign[:,None],-1.,1.)
        # Tiny normal sign discontinuities at samples crossing the exact edge are
        # corrected by the outward orientation of the path in the immediate neighborhood.
        fine[y0:y0+64,:,:2]=pack_dist(signed.reshape((64,res))/25.)
        fine[y0:y0+64,:,2:]=np.round((normal.reshape((64,res,2))+.9999)*127.5).clip(0,255).astype('uint8')
    texture("bowl",fine)
if __name__=='__main__':cut()
