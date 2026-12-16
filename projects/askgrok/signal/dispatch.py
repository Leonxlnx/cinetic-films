"""Prime the dispatch with one letter per invitee.
The centres in the display numeral and the moving letters use identical contours.
The lattice is fitted rather than culled, so that no two neighbours can share a slot."""
from studio import *
from desktop import sample
from lines import CAPTIONS

def pins():
    s,n,w,k=CAPTIONS[8]
    a=place(s,0.,0.,n,w,k,INTER)
    half=(a.clusters[0].ink[0]+a.clusters[4].ink[2])*.5
    gap=(a.clusters[4].ink[2]+a.clusters[5].ink[0])*.5
    print('half',half,'gap',gap)
    W,H,ss=260,108,10
    def draw(c):
        return write(c,s,W*.5-half,H*.5,n,w,k,INTER,0xffffff)
    im=sample(draw,W,H,ss)
    outline=sdf(im[...,3],ss,0.816)
    count=1200
    aspect=1.3804
    estimate=np.sqrt(np.sum(outline<0)/(ss*ss*aspect*count))
    print('rise estimate',estimate)
    # A shared rhythm between rows. Alternate by only a few percent, like a compositor's quoins.
    trials=[]
    for rise in estimate*np.linspace(.982,1.022,27):
        for ratio in aspect*np.linspace(.983,1.03,9):
            c,r=np.meshgrid(np.arange(-68,69,dtype='f4'),np.arange(-30,31,dtype='f4'))
            for phase in np.linspace(-.4,.4,5):
                x=(c+phase+.128*(r%2-.5))*rise*ratio
                y=(r-.14)*rise
                x,y=x.astype('f4'),y.astype('f4')
                m=cv.remap(outline,(x+W/2)*ss-.5,(y+H/2)*ss-.5,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=64)
                good=(m<0)
                if np.sum(good)==count:
                    trials.append((abs(rise-estimate)*.75+abs(ratio-aspect)*.3-np.min(abs(m)),rise,ratio,x[good],y[good]))
    print(len(trials),'fits')
    _,rise,ratio,x,y=min(trials,key=lambda t:t[0])
    x=x.astype('f8');y=y.astype('f8')
    pts=np.stack([x,y],axis=-1)
    assert len(np.unique(pts,axis=0))==count
    print('rise',rise,'pitch',rise*ratio,'range',x.min(),x.max(),y.min(),y.max())
    # Divide each half into strips of 30, sorted into 20 natural release times.
    side=np.argsort(np.argsort(x))//600
    rows=np.zeros_like(x)
    cols=np.zeros_like(x)
    for h in range(2):
        section=np.where(side==h)[0]
        rank=np.argsort(np.argsort(y[section]+(.32-h*.64)*x[section]))
        rows[section]=rank//30
        for r in range(20):
            indices=section[rank//30==r]
            cols[indices]=np.argsort(np.argsort(x[indices]-.21*y[indices]))
    cols+=30*side
    assert len(np.unique(np.stack([cols,rows],axis=-1),axis=0))==count
    # Allocate 1200 unique stagger times on a ruled surface.
    ax=(cols-29.5)/29.5
    ay=(rows-9.5)/9.5
    tx=x/(.5*(x.max()-x.min()))
    travel=abs(ax)
    t0=(1-travel)*.64+.23*(ay*.45+.55)+.13*np.cos(ax*3.23+ay)
    t1=.018+(.506*tx+.51)*.802+.083*ay+.061*np.sin(ay*4.-tx*5.)
    band=np.stack([ax,ay,t0,t1],axis=1)
    # Rasterise the preceding 271px flap on a regular orthogonal lattice. Re-use the
    # very same addresses to take the silver foil apart, including the negative-space V.
    rrw=177.37*.766
    best=None
    for nc in range(35,42):
        for nr in range(32,40):
            xx,yy=np.meshgrid(np.linspace(-177.37,177.37,nc,endpoint=False)+177.37/nc,np.linspace(-125.37,125.37,nr,endpoint=False)+125.37/nr)
            edge=np.stack([abs(xx)-139,abs(yy)-87],-1)
            dist=np.minimum(np.max(edge,axis=-1),0)+np.linalg.norm(np.maximum(edge,0),axis=-1)-38.37
            slit=31.2-.716*(np.sqrt(xx*xx+8.5**2)-8.5)
            d=np.maximum(dist,6.46-.825*abs(yy-slit))
            if d.size<1200:continue
            thresh=np.sort(d.ravel())[1199]
            score=abs(thresh)+.283*abs(nc-nr)
            if best is None or score<best[0]:best=(score,nc,nr,xx,yy,d,thresh)
    score,nc,nr,xx,yy,d,thresh=best
    print('pinface',nc,nr,thresh)
    byink=np.argsort(d.ravel())[:1200]
    sx,sy=xx.ravel()[byink],yy.ravel()[byink]
    ix=np.argsort(sy-.072*sx)
    face=np.zeros((1200,4))
    # Divide the source by y first to avoid crossing horizontal streams.
    for j in range(20):
        local=ix[60*j:60*j+60];local=local[np.argsort(sx[local])]
        indices=np.where(rows==j)[0];indices=indices[np.argsort(cols[indices])]
        face[indices,0]=sx[local]*.766
        face[indices,1]=sy[local]*.766
    face[:,2]=354.74*.766/nc
    face[:,3]=250.74*.766/nr
    atlas=np.array([np.stack([x,y,np.full(count,rise),np.full(count,rise*ratio)],axis=1),band,face],dtype='<f4')
    assert all(map(np.isfinite,atlas.flat))
    with (A/'inkpost.flt').open('wb') as h:
        h.write(struct.pack('<III',count,atlas.shape[0],4));h.write(atlas.tobytes())
    (D/'dispatch.json').write_text(json.dumps({'centres':count,'rise':rise,'pitch':ratio*rise,
                         'offset':half,'mask':gap,'outline':a.ink,'fits':len(trials)},indent=1),'utf8')
if __name__=='__main__':pins()
