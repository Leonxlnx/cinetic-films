"""What appears on the paper where the two words used to be?"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from reply import *
def paper():
    p,c=ui.page(2176,1392,.5,0xCEEEE5)
    c.translate(128,156)
    g.rr(c,90,50,1740,2100,55,0xFFFFFF)
    g.xf(c,0,0)
    g.box(c,90,234,1740,1100)
    c.translate(0,-SCROLL)
    answer(c,True)
    c.restore()
    maincap(c,'Chat',157,142,75,0x1C1C1F,533)
    g.line(c,90,234,1830,234,3.8,ui.rule)
    return np.ascontiguousarray(ui.result(p)[:,:,:3])
def softstep(a,b,x):
    k=np.clip((x-a)/(b-a),0.,1.)
    return k*k*(3.-2.*k)
def mask(s,x,y,id):
    u=(x+160.)*7.-.5;v=(y+64.+128.*id)*7.-.5
    return cv.remap(s,u,v,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=-500)/7.
def layers(t,paper,atlas,w=352):
    ppu=1920./w
    Y,X=np.mgrid[:w*9//16,:w].astype('f')
    X=(X+.5)*ppu-960.;Y=(Y+.5)*ppu-540.
    lean=ease(t,41.47,43.159)
    z=1.+.135*sin(pi*lean)
    x=X/z;y=Y/z-lean*151.
    orig=cv.remap(paper,(x+1088.)*.5,(y+696.)*.5,cv.INTER_LINEAR).astype('f')/255.
    black=np.array([.038,.041,.046],'f')
    on=soft(t,41.899,42.766)
    flat=softstep(X-143.,X+143.,-1160.+2320.*on)
    D=[flat,0.,0.]
    a=[]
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
        scale=mix(RZ/WORD_MASK_SIZE,extend,turn)*(1.+.18*contact+.125*velocity)
        dx=mix((x-ox)*z,X-ex,turn)
        dy=mix((y-oy)*z,Y-ey,turn)+velocity*(74.,-113.)[j]
        u=(dx*cos(th)+dy*sin(th))/scale
        v=(dy*cos(th)-dx*sin(th))/scale
        px=np.clip(u,-147.,147.);py=np.clip(v,-61.,61.)
        d=mask(atlas,px,py,j)-np.hypot(u-px,v-py)
        core=softstep(-ppu*.84/scale,ppu*.84/scale,d)
        dye=np.array([1.,.092,.147] if not j else [.053,.912,.429],'f')
        pigment=mix(np.array([.149,.157,.169],'f'),dye,up)
        grip=ease(t,41.744+j*.377,42.819+j*.282)
        edge=softstep(-ppu*.84,ppu*.84,d*scale+grip*1487.)
        D[1]=np.maximum(D[1],edge)
        # Fill originates in the exact glyph in the document. The camera
        # can then follow both pieces without attaching the iris to either.
        rx=(x-ox)*WORD_MASK_SIZE/RZ;ry=(y-oy)*WORD_MASK_SIZE/RZ
        px=np.clip(rx,-147.,147.);py=np.clip(ry,-61.,61.)
        lift=mask(atlas,px,py,j)
        reach=np.maximum(np.abs(rx-px),np.abs(ry-py))
        rise=soft(t,41.776+j*.235,42.936+j*.08)**1.98
        top=softstep(-ppu,ppu,lift-reach+1470.*rise)
        D[2]=np.maximum(D[2],top*soft(t,41.746+j*.21,41.84+j*.21))
        a.append((core[:,:,None],pigment))
    ims=[]
    for shift in D:
        colors=mix(orig,black,shift[:,:,None])
        for energy,pigment in a:colors=mix(colors,pigment,energy)
        ims.append((np.clip(colors,0,1)*255.).astype('uint8')[:,:,::-1])
    return np.hstack(ims)
if __name__=='__main__':
    p=paper()
    atlas=wordmask().astype('f')
    ims=[]
    for t in (41.69,41.93,42.086,42.235,42.37,42.56,42.723,43.09):
        ims.append(layers(t,p,atlas))
    cv.imwrite(str(F/'lift.png'),np.vstack(ims),[cv.IMWRITE_PNG_COMPRESSION,1])

