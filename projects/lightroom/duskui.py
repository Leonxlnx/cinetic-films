"""Second, separate Lightroom detail view. Select Landscape, then Water."""
from masks import *
from ink import box
FRAME_A=(391.,575.)
FRAME_B=(594.,575.)
STRIP=(192.,108.)
LANDSCAPE=(888.,235.)
WATER=(889.,376.)
CREATE=(1087.,498.)
def polygon(c,x,y,r,n=5,i=0x9b9b9b):
    vertices=[]
    for j in range(2*n):
        a=j*pi/n
        size=r*(1. if j%2==0 else .44)
        vertices.append((x+size*sin(a),y-size*cos(a)))
    path(c,vertices,i=i,closed=True)
def bar(scale=FACTOR):
    screen=sk.Surface(724*scale,46*scale)
    c=screen.getCanvas();c.scale(scale,scale);c.clear(0xff2e2e2e)
    for x in [9.,37.]:
        for a in range(2):
            for b in range(3):rr(c,x+b*5,17+a*6,4.,5.,.26,0x939393)
    rr(c,67.,17.,6.2,11.,.4,0x939393);rr(c,75.,17.,6.2,11.,.4,0x939393)
    rr(c,94.,17.,16.,11.,.4,0xf7f7f7)
    line(c,124.,12.,124.,34.,.9,0x494949)
    for j in range(3):line(c,143.,18.+j*4.,158.-j*4.,18.+j*4.,1.4,0x9e9e9e)
    check(c,166.,21.,0x9e9e9e)
    rr(c,245.,10.,151.,25.,11.92,0x181818)
    for j in range(5):polygon(c,265.+17.*j,22.3,6.42,i=0xa0a0a0)
    line(c,344.,15.,344.,31.,.84,0x495052)
    for j in range(2):
        xf(c,356.+j*20.,18.)
        path(c,[(0.,11.),(0.,-.7),(4.,-1.6),(10.,.3),(10.,7.),(4.,5.3),(0.,6.2)],1.,0xa3a3a3)
        if j:line(c,4.,1.,7.,4.,.87,0x999999);line(c,4.,4.,7.,1.,.87,0x999999)
        c.restore()
    rr(c,405.,10.,144.,25.,12.,0x181818)
    label(c,'Copy Edit Settings',417.,22.,13.4,0xb3b3b3)
    line(c,519.,16.,519.,29.,.82,0x4c4c4c)
    disk(c,534.,22.4,4.7,0xb1b1b1,1.,1.3)
    for j in range(8):
        a=j*pi*.25
        disk(c,534.+cos(a)*5.48,22.4+sin(a)*5.48,1.,0x9b9b9b)
    label(c,'Fit',597.,22.,14.,0xf3f3f3,'semi')
    label(c,'100%',623.,22.,13.7,0x9f9f9f)
    check(c,660.,21.)
    rr(c,683.,15.,16.5,10.5,.4,0xa2a2a2,1.,1.2)
    for j in range(4):rr(c,683.+4.56*j,27.7,3.2,2.4,.1,0x9a9a9a)
    line(c,710.,13.,710.,31.,1.41,0xe7e7e7)
    for side in (-1,1):rr(c,710.+side*5.-3.,17.,6.,10.,.25,0x8e8e8e)
    return screen
def panel(frame=None):
    screen,c=base(frame)
    rr(c,858.,43.,286.,120.,0.,0x242424)
    label(c,'Create New Mask',879.,199.,16.,LIGHT,'semi')
    for j in [-1,0,1]:disk(c,1079.+6.*j,199.,1.47,0x9d9d9d)
    line(c,1106.,194.,1116.,204.,1.25,GREY)
    line(c,1106.,204.,1116.,194.,1.25,GREY)
    label(c,'Landscape',880.,241.,14.7,0xcecece)
    for j,key in enumerate(['Sky','Mountains','Vegetation','Water','Snow','Natural Ground']):
        y=274.+j*34.
        rr(c,883.,y-6.,12.,12.,1.52,0xb2b2b2,1.,1.)
        label(c,key,906.,y,14.61,0xb0b0b0 if key!='Water' else LIGHT)
    label(c,'Cancel',1012.,498.,14.34,0xd1d1d1,'text',.5)
    rr(c,1051.,481.5,72.,33.,16.5,0x0876e3)
    label(c,'Create',1087.,498.,14.5,0xfcfcfc,'semi',.5)
    return screen
def wet(frame=None):
    screen=active(True,frame);c=screen.getCanvas()
    rr(c,876.,181.,130.,35.,0.,0x242424)
    label(c,'Water',881.,199.,16.3,0xf7f7f7,'semi')
    rr(c,796.,175.,31.,30.,2.,0x242424)
    tiny(c,811.5,190.,0,0xcccccc)
    label(c,'0',1121.,451.,13.9,0xa4a4a4,'text',1.)
    slider(c,882.,471.,239.,0.,False)
    water=np.load(TEX/'banks.npy',mmap_mode='r')[:,:,0]
    icon=cv.resize(water,(210,118),interpolation=cv.INTER_AREA)
    rgba=np.ones((118,210,4),'u1')*255
    rgba[:,:,:3]=icon[:,:,None]
    matte=sk.Image.fromarray(rgba,colorType=sk.kRGBA_8888_ColorType)
    c.drawImageRect(matte,rect(786,136.75,40,22.5),sk.SamplingOptions(sk.FilterMode.kLinear))
    return screen
def make():
    for key,source in [('strip',bar),('landscape',panel),('wet',wet)]:
        budget(ROOT)
        screen=source()
        a=screen.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
        np.save(TEX/(key+'.npy'),np.ascontiguousarray(a[:,:,:3]))
    pic=np.load(TEX/'lake.npy',mmap_mode='r')
    im=cv.resize(pic[:,:,:3],(512,288),interpolation=cv.INTER_AREA)
    hist=np.array([np.bincount(q,minlength=256) for q in im.reshape(-1,3).T])
    field=gaussian_filter1d(hist.astype('f4'),1.20,axis=1)
    np.save(TEX/'dusk-graph.npy',np.ascontiguousarray((field/field.max()).T[None]))
if __name__=='__main__':make()
