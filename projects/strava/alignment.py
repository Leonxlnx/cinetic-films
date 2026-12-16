"""Check the visual centre of SS.38 against 2023 aerial imagery.
The source is 1,920 samples per kilometre. All offsets are in projected metres.
"""
from prep import ROOT,C,A,np,cv,budget,gaussian_filter1d
cv.setNumThreads(1)
def ortho():
    tiles=sorted(A.glob('pass-*.jpg'))
    out=np.empty((5760,5760,3),'uint8')
    for j,f in enumerate(tiles):
        row,col=divmod(j,3)
        out[1920*row:1920*(row+1),1920*col:1920*(col+1)]=cv.imread(str(f))
    return out
def uv(track):
    return ((track[...,:2]*[1.,-1.]+np.array([1200.,1872.]))*5760./3072.-.5).astype('float32')
def normals(path):
    d=np.gradient(gaussian_filter1d(path[:,:2],2.3,axis=0),axis=0)
    return (d[:,::-1]*[-1.,1.])/np.maximum(.03,np.linalg.norm(d,axis=1))[:,None]
def orthoStrip(photo,path):
    ords=path[17451:24651,:2]
    off=normals(path)[17451:24651]
    spread=np.linspace(-10.,10.,81)
    tracks=ords[None,:,:]+spread[:,None,None]*off[None,:,:]
    coords=uv(tracks)
    strip=cv.remap(photo,coords,None,cv.INTER_CUBIC)
    stack=np.zeros((8*96,900,3),'uint8')
    for j in range(8):
        rows=strip[:,j*900:(j+1)*900]
        y=96*j
        stack[y:y+81]=rows
        cv.putText(stack,str(17451+j*900),(2,y+94),cv.FONT_HERSHEY_SIMPLEX,.42,(255,255,255),1,cv.LINE_AA)
        for k in range(0,900,50):
            cv.line(stack,(k,y+40),(k+4,y+40),(18,215,255),1)
    return stack
def plate(photo,path):
    table=np.zeros((3*264,3*264,3),'uint8')
    points=uv(path)
    for j,dist in enumerate((18835,19318,20011,20650,21108,21980,22640,23392,24213)):
        top,left=divmod(j,3)
        ref=np.round(points[dist]).astype(int)
        spread=np.arange(-132.,132.)*.62
        u,v=np.meshgrid(spread,spread)
        img=cv.remap(photo,(u+ref[0]).astype('float32'),(v+ref[1]).astype('float32'),cv.INTER_CUBIC)
        sub=np.round((points-ref)/.62+132.).astype(int)
        valid=(np.abs(sub-132.)<136).all(axis=1)
        for k in np.flatnonzero(valid)[::3]:
            cv.circle(img,tuple(sub[k]),1,(30,201,255),-1,cv.LINE_AA)
        cv.putText(img,str(dist),(2,19),cv.FONT_HERSHEY_SIMPLEX,.48,(255,255,255),1,cv.LINE_AA)
        table[top*264:top*264+264,left*264:left*264+264]=img
    return table
def registration(photo,path):
    """Match the projected centreline to the asphalt between both shoulders."""
    from scipy.ndimage import uniform_filter1d
    coords=path[17451:24651,:2]
    off=normals(path)[17451:24651]
    spread=np.linspace(-10.,10.,81)
    tracks=coords[None,:,:]+spread[:,None,None]*off[None,:,:]
    strip=cv.remap(photo,uv(tracks),None,cv.INTER_CUBIC)
    b,g,r=np.moveaxis(strip.astype('float32'),2,0)
    chroma=np.hypot(g-b,.75*(r-g))
    luma=.155*b+.666*g+.179*r
    asphalt=np.exp(-.5*(chroma/13.)**2-.5*((luma-151.)/50.)**2)
    asphalt=gaussian_filter1d(asphalt,2.25,axis=1)
    centres=spread[27:54]
    candidates=[]
    for radius in (9,10,11,12,13):
        inside=uniform_filter1d(asphalt,2*radius+1,axis=0)
        gaps=uniform_filter1d(asphalt,9,axis=0)
        merit=inside[27:54]-.35*gaps[23-radius:50-radius]-.35*gaps[31+radius:58+radius]
        candidates.append(merit-.016*abs(radius-11))
    merit=np.max(candidates,axis=0)-.017*centres[:,None]**2
    best=merit.max(axis=0)
    prob=np.exp((merit-best[None,:])/.057)
    centre=np.sum(prob*centres[:,None],axis=0)/np.sum(prob,axis=0)
    w=np.clip((best-.27)/.32,0.,1.)
    w[:135]=0.
    w[-92:]=0.
    avg=gaussian_filter1d(centre*w,4.0)/np.maximum(.17,gaussian_filter1d(w,4.0))
    k=np.linalg.norm(np.gradient(off,axis=0),axis=1)
    curvature=gaussian_filter1d(k,5.4)
    blend=np.clip((curvature-.013)/.047,0.,1.)
    xy=coords+avg[:,None]*off*(1.-.84*blend)[:,None]
    smooth=gaussian_filter1d(xy,5.4,axis=0)
    bends=gaussian_filter1d(xy,1.12,axis=0)
    adjusted=smooth+(bends-smooth)*blend[:,None]
    revised=path.copy()
    revised[17451:24651,:2]=adjusted
    revised[17451:17480,:2]=coords[:29]
    return revised
if __name__=='__main__':
    budget(ROOT)
    photo=ortho()
    path=np.load(C/'route.npy')
    print(path[17401::500].round())
    refined=registration(photo,path)
    print('Offset in m',np.percentile(np.linalg.norm((refined-path)[18000:24400,:2],axis=1),[5,25,50,75,95,100]))
    np.save(C/'registration.npy',refined)
    for name,p in [('registered',refined)]:
        cv.imwrite(str(ROOT/'review'/f'{name}-strip.png'),orthoStrip(photo,p))
        cv.imwrite(str(ROOT/'review'/f'{name}-photo.jpg'),plate(photo,p),[cv.IMWRITE_JPEG_QUALITY,96])
