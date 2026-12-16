"""Light entering the 10-second water surface. All type is live vector data."""
from fraction import *
from lakeplate import generate
def print_title():
    for style in range(3):
        w,h=2560,1440
        screen=sk.Surface(w,h);c=screen.getCanvas();c.clear(0);c.translate(w/2,h/2);c.scale(80.,80.)
        if style==0:
            ten=text_on_gate(c,'10','bold',-.042,-1.7,8.74,.94,-.31)
            duration=text_on_gate(c,'seconds.','italic',-.046,5.34,3.37,1.)
        elif style==1:
            ten=text_on_gate(c,'10','bold',-.064,-.36,8.77,.92,-7.03)
            duration=text_on_gate(c,'seconds.','italic',-.041,1.35,3.59,1.,7.29)
        else:
            ten=text_on_gate(c,'10','italic',-.062,-1.769,8.95,1.13,-.667)
            duration=text_on_gate(c,'seconds.','italic',-.043,5.44,3.02,1.)
        print(style,'widths',ten,duration)
        np.save(TEX/f'water-words-{style}.npy',signed(screen))
def anticipate():
    # Plate behind the rocks. Spread only the neighboring water, preserving
    # every source pixel outside the area hidden by one of the foregrounds.
    a=np.load(TEX/'lake.npy',mmap_mode='r')
    b=np.load(TEX/'banks.npy',mmap_mode='r')
    p=cv.resize(a,(1536,864),interpolation=cv.INTER_AREA)
    q=cv.resize(b,(1536,864),interpolation=cv.INTER_AREA)
    water=q[:,:,0]
    dist=cv.distanceTransform(np.uint8(water>128),cv.DIST_L2,5)
    shore=cv.distanceTransform(np.uint8(water<128),cv.DIST_L2,5)
    border=np.uint8(np.clip((dist-shore)/11.*127.+128.,0.,255.))
    np.save(TEX/'water-edge.npy',border)
    # Answer an exposed edge with the color of neighboring visible lake.
    matte=cv.dilate(np.uint8(water<128),np.ones((4,4),'u1'))
    filled=cv.resize(p[:,:,:3],(768,432),interpolation=cv.INTER_AREA)
    flags=cv.resize(matte,(768,432),interpolation=cv.INTER_NEAREST)
    recover=cv.inpaint(filled[176:],flags[176:],3.,cv.INPAINT_NS)
    filled[176:]=recover
    out=cv.resize(filled,(1536,864),interpolation=cv.INTER_CUBIC)
    np.save(TEX/'concealed.npy',out)
    # Measure local flow from gradient orientation in the original long
    # exposure. A curl around the two visible eddies carries the silver foam.
    p=cv.resize(a,(2048,1152),interpolation=cv.INTER_AREA)
    y,x=np.mgrid[0:1152,0:2048].astype('f4')
    gray=cv.cvtColor(p,cv.COLOR_RGBA2GRAY).astype('f4')/255.
    u=cv.Sobel(gray,cv.CV_32F,1,0,ksize=3)
    v=cv.Sobel(gray,cv.CV_32F,0,1,ksize=3)
    soft=lambda a:cv.GaussianBlur(a,(41,41),6.6)
    tangent=.5*np.arctan2(-2.*soft(u*v),soft(v*v-u*u))
    coherence=np.clip(np.sqrt(soft(v*v+u*u))*.2,0.,1.)
    flow=np.stack([np.cos(tangent),np.sin(tangent)],axis=2)
    for px,py,k in [(480.,592.,.86),(293.,542.,.57),(648.,524.,.77)]:
        dx=x/1.6-px;dy=(y/1.6-py)*3.1
        radius=np.sqrt(dx*dx+dy*dy)
        a=np.exp(-(radius*.0066)**2)*k
        circular=np.stack((dy,-dx*.32),axis=2)/np.maximum(radius,1.)[:,:,None]
        flow=flow*(1.-a[:,:,None])+circular*a[:,:,None]
    field=np.stack((flow[:,:,0],flow[:,:,1],coherence),2)
    np.save(TEX/'streams.npy',np.asarray(field,'f2'))
    print('Recovered shore, foam currents and depth',flush=True)
if __name__=='__main__':generate();print_title();anticipate()
