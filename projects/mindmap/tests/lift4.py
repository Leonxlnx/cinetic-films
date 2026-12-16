"""Clock the black edge to the two pitched departures."""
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
    front=(-1264.+803.*soft(t,41.464,41.897)+460.*soft(t,41.802,42.303)+1536.*soft(t,42.236,42.914))
    bend=.078*Y+.00033*(Y+193.)**2
    d=front-X-bend
    blank=softstep(-206.,72.,d)
    D=[mix(orig,black,blank[...,None])]
    for pitch,width,peak in ((22.,296.,.805),(24.,383.,.623)):
        height=pitch*3.
        n=np.floor(Y/height);m=np.floor(X/pitch)
        core=(m+.5)*pitch
        h=(n+.5)*height
        offset=front-(core+.078*h+.00033*(h+193.)**2)
        dye=m%3.
        late=(dye==2.)*.18*width
        rise=softstep(-.61*width,-.061*width,offset)
        fall=1.-softstep(-.238*width,.357*width,offset+late)
        gain=fall*rise
        dx=np.abs(X-core)-pitch*.418
        dy=np.abs(Y-h)-height*.461
        r=pitch*.346
        shape=np.hypot(np.maximum(0.,dx+r),np.maximum(0.,dy+r))+np.minimum(0.,np.maximum(dx+r,dy+r))-r
        strip=softstep(ppu*.76,-ppu*.76,shape)
        dye=np.array([[1.,.092,.147],[.053,.912,.429],[.094,.265,.981]])[dye.astype(int)]
        light=dye*orig*(gain*(.81*strip+.19*np.exp(-np.abs(shape)*.129)))[...,None]
        color=mix(orig,black,softstep(-.637*width,-.039*width,d)[...,None])+peak*light
        D.append(color)
    for j in range(2):
        hit=(41.719,42.272)[j]
        turn=ease(t,41.779+j*.242,43.071+j*.161)
        contact=exp(-((t-hit-.074)/.249)**2)
        ox=(RED,GREEN)[j]-960.
        oy=936.-SCROLL-540.
        ex=(-264.,151.)[j];ey=(-218.,186.)[j]
        extend=(5.56,4.83)[j]
        velocity=sin(pi*turn)
        th=(-.228,.213)[j]*velocity
        scale=mix(RZ/WORD_MASK_SIZE,extend,turn)*(1.+.18*contact*soft(t,hit-.027,hit+.155)+.125*velocity)
        dx=mix((x-ox)*z,X-ex,turn)
        dy=mix((y-oy)*z,Y-ey,turn)+velocity*(74.,-113.)[j]
        u=(dx*cos(th)+dy*sin(th))/scale
        v=(dy*cos(th)-dx*sin(th))/scale
        px=np.clip(u,-147.,147.);py=np.clip(v,-61.,61.)
        dist=mask(atlas,px,py,j)-np.hypot(u-px,v-py)
        core=softstep(-ppu*.84/scale,ppu*.84/scale,dist)
        dye=np.array([1.,.092,.147] if not j else [.053,.912,.429],'f')
        for n,bg in enumerate(D):
            light=softstep(-.187,.054,t-hit-(u/(97.+45.*j))*.065+.014)
            pigment=mix(np.array([.149,.157,.169],'f'),dye,light[...,None])
            if n==2:
                shade=softstep(-62.,-7.,dist*scale)*.835*light
                bg=mix(bg,black,shade[...,None])
            D[n]=mix(bg,pigment,core[:,:,None])
    return np.hstack([(np.clip(colors,0,1)*255.).astype('uint8')[:,:,::-1] for colors in D])
if __name__=='__main__':
    p=paper()
    atlas=wordmask().astype('f')
    ims=[]
    for t in (41.594,41.689,41.754,41.834,41.975,42.093,42.192,42.294,42.453,42.583):
        ims.append(layers(t,p,atlas))
    cv.imwrite(str(F/'lift4.png'),np.vstack(ims),[cv.IMWRITE_PNG_COMPRESSION,1])
