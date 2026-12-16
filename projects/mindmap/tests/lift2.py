"""Paper turns, the two word masks hang behind it."""
from lift import *
black=np.array([.038,.041,.046],'f')
def layers(t,paper,atlas,w=336):
    ppu=1920./w
    Y,X=np.mgrid[:w*9//16,:w].astype('f')
    X=(X+.5)*ppu-960.;Y=(Y+.5)*ppu-540.
    lean=ease(t,41.47,43.159)
    z=1.+.135*sin(pi*lean)
    x=X/z;y=Y/z-lean*151.
    orig=cv.remap(paper,(x+1088.)*.5,(y+696.)*.5,cv.INTER_LINEAR).astype('f')/255.
    on=soft(t,41.899,42.766)
    flat=softstep(X-143.,X+143.,-1160.+2320.*on)
    D=[mix(orig,black,flat[...,None])]
    # hinge a set of vertical flaps. Text is already punched out,
    # register the two colors while the untouched clause turns away.
    for skew in (0,-1):
        field=x+960.-skew*54.
        stock=field/432.
        ident=np.floor(stock)
        start=41.683+.172*ident
        k=softstep(start,start+.379,t)
        lift=k*np.pi*.5
        u=(stock-ident-.5)*432.
        taper=np.sin(lift)*(skew/1875.)
        convex=np.maximum(.032,np.cos(lift)-u*taper)
        v=u/convex
        d=np.abs(v)-216.
        roll=1.+v*taper
        qx=x+v-u;qy=y*roll
        photo=cv.remap(paper,(qx+1088.)*.5,(qy+696.)*.5,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT).astype('f')/255.
        edge=softstep(-ppu,ppu,-d*convex)
        cont=softstep(.001,.08,k)
        light=(.944+.056*np.cos(lift)-.471*k**2-.43*cont*np.exp(-np.abs(d)*.036))
        fade=1.-softstep(.94,1.,k)
        plane=photo*light[...,None]
        folded=mix(black,plane,(fade*edge)[...,None])
        D.append(mix(orig,folded,cont[...,None]))
    for j in range(2):
        turn=ease(t,41.712+j*.19,43.071+j*.161)
        contact=exp(-((t-41.719-j*.553)/.269)**2)
        up=soft(t,41.624+j*.54,41.992+j*.54)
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
        d=mask(atlas,px,py,j)-np.hypot(u-px,v-py)
        core=softstep(-ppu*.84/scale,ppu*.84/scale,d)
        dye=np.array([1.,.092,.147] if not j else [.053,.912,.429],'f')
        for n,bg in enumerate(D):
            light=(up if not n else soft(t,(41.64,41.91)[j],(41.926,42.146)[j]))
            pigment=mix(np.array([.149,.157,.169],'f'),dye,light)
            D[n]=mix(bg,pigment,core[:,:,None])
    return np.hstack([(np.clip(colors,0,1)*255.).astype('uint8')[:,:,::-1] for colors in D])
if __name__=='__main__':
    p=paper()
    atlas=wordmask().astype('f')
    print(RED,GREEN)
    ims=[]
    for t in (41.717,41.831,41.931,42.03,42.125,42.244,42.418,42.6,42.747):
        ims.append(layers(t,p,atlas))
    cv.imwrite(str(F/'lift2.png'),np.vstack(ims),[cv.IMWRITE_PNG_COMPRESSION,1])
