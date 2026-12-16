"""From the backlight of the chat to the light of two printed voices."""
from lift import *
black=np.array([.038,.041,.046],'f')
def layers(t,paper,atlas,w=352):
    ppu=1920./w
    Y,X=np.mgrid[:w*9//16,:w].astype('f')
    X=(X+.5)*ppu-960.;Y=(Y+.5)*ppu-540.
    lean=ease(t,41.47,43.159)
    z=1.+.135*sin(pi*lean)
    x=X/z;y=Y/z-lean*151.
    orig=cv.remap(paper,(x+1088.)*.5,(y+696.)*.5,cv.INTER_LINEAR).astype('f')/255.
    on=soft(t,41.529,42.781)
    flat=softstep(X-348.,X+124.,-1190.+2590.*on)
    D=[mix(orig,black,flat[...,None])]
    field=x+960.-18.
    stock=field/391.
    ident=np.maximum(0,np.floor(stock))
    start=41.604+.163*ident
    k=softstep(start,start+.377,t)
    lift=k*np.pi*.5
    u=(stock-ident-.5)*391.
    taper=np.sin(lift)*(-1./1507.)
    convex=np.maximum(.032,np.cos(lift)-u*taper)
    v=u/convex
    d=np.abs(v)-195.5
    roll=1.+v*taper
    qx=x+v-u;qy=y*roll
    photo=cv.remap(paper,(qx+1088.)*.5,(qy+696.)*.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT).astype('f')/255.
    edge=softstep(-ppu,ppu,-d*convex)
    cont=softstep(.001,.08,k)
    light=(.944+.056*np.cos(lift)-.801*k**2-.302*cont*np.exp(-np.abs(d)*.036))
    fade=1.-softstep(.94,1.,k)
    plane=photo*light[...,None]
    folded=mix(black,plane,(fade*edge)[...,None])
    D.append(mix(orig,folded,cont[...,None]))
    # White is the sum of all three channels. At the edge of shadow
    # their individual lights become visible, and the blue turns off.
    pitch=28.
    height=pitch*3.
    m=np.floor((X+960.)/pitch);n=np.floor(Y/height)
    m2=np.floor(m/3.)
    core=(m2+.5)*3.*pitch-960.
    h=(n+.5)*height
    shade=core+(.064*h+.00062*(h+176.)**2)
    offset=(-990.+2430.*soft(t,41.58,42.72))-shade
    # shutter ribbon behind the lit text
    dye=m%3.
    shift=offset+(dye==2.)*164.-np.mod(n,2.)*26.
    reveal=softstep(-318.,-93.,offset)
    spark=1.-softstep(-34.,196.,shift)
    dx=np.abs(X+960.-(m+.5)*pitch)-pitch*.416
    dy=np.abs(Y-h)-height*.467
    r=8.
    strip=np.hypot(np.maximum(0.,dx+r),np.maximum(0.,dy+r))+np.minimum(0.,np.maximum(dx+r,dy+r))-r
    strip=softstep(ppu*.76,-ppu*.76,strip)
    mask=np.array([[1.,.092,.147],[.053,.912,.429],[.094,.265,.981]])[dye.astype(int)]
    light=mask*orig*(spark*strip)[...,None]
    color=mix(orig,black+light,reveal[...,None])
    D.append(color)
    for j in range(2):
        turn=ease(t,41.755+j*.217,43.071+j*.161)
        contact=exp(-((t-41.819-j*.453)/.269)**2)
        up=soft(t,(41.64,41.9)[j],(41.926,42.146)[j])
        ox=(RED,GREEN)[j]-960.
        oy=936.-SCROLL-540.
        ex=(-264.,151.)[j];ey=(-218.,186.)[j]
        extend=(5.56,4.83)[j]
        velocity=sin(pi*turn)
        th=(-.228,.213)[j]*velocity
        scale=mix(RZ/WORD_MASK_SIZE,extend,turn)*(1.+.18*contact*soft(t,41.814,42.082)+.125*velocity)
        dx=mix((x-ox)*z,X-ex,turn)
        dy=mix((y-oy)*z,Y-ey,turn)+velocity*(74.,-113.)[j]
        u=(dx*cos(th)+dy*sin(th))/scale
        v=(dy*cos(th)-dx*sin(th))/scale
        px=np.clip(u,-147.,147.);py=np.clip(v,-61.,61.)
        d=mask0(atlas,px,py,j)-np.hypot(u-px,v-py)
        core=softstep(-ppu*.84/scale,ppu*.84/scale,d)
        dye=np.array([1.,.092,.147] if not j else [.053,.912,.429],'f')
        for n,bg in enumerate(D):
            light=(up if n==1 else soft(t,(41.64,41.94)[j],(41.926,42.215)[j]))
            pigment=mix(np.array([.149,.157,.169],'f'),dye,light)
            D[n]=mix(bg,pigment,core[:,:,None])
    return np.hstack([(np.clip(colors,0,1)*255.).astype('uint8')[:,:,::-1] for colors in D])
mask0=mask
if __name__=='__main__':
    p=paper()
    atlas=wordmask().astype('f')
    ims=[]
    for t in (41.717,41.831,41.931,42.03,42.125,42.244,42.418,42.55,42.717):
        ims.append(layers(t,p,atlas))
    cv.imwrite(str(F/'lift3.png'),np.vstack(ims),[cv.IMWRITE_PNG_COMPRESSION,1])
