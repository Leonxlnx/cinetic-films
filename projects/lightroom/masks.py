"""Additional desktop panels for the two selective adjustments."""
from control import *
from ink import pointer
from scipy.ndimage import gaussian_filter1d
EDIT=0x2d2d2d
LIGHT=0xe7e7e7
GREY=0x9a9a9a
DULL=0x737373
SUBJECT=(907,132)
SKY=(1001,132)
BACKDROP=(1095,132)
DOT=(1173.,288.)
def subject(c,x,y,mode=0,i=0x888888):
    xf(c,x,y)
    if mode:
        for xx in range(-12,13,3):
            disk(c,xx,-9.,.73,i);disk(c,xx,9.,.73,i)
        for yy in range(-6,7,3):
            disk(c,-12.,yy,.73,i);disk(c,12.,yy,.73,i)
        rr(c,-9.,-7.1,18.,14.1,.4,i)
        i=0x252525
    else:
        for j in range(13):
            a=pi*(j/12.*1.26-.13)
            disk(c,7.88*cos(a),-2.-8.21*sin(a),.73,i)
        for j in range(8):
            a=pi*(j+.5)/8.
            disk(c,11.44*cos(a),9.-6.2*sin(a),.74,i)
    disk(c,0.,-.9,4.1,i)
    path(c,[(-8.,8.21),(-8.,2.8,-2.,4.7,-2.,1.4),(2.,1.4),(2.,4.7,8.,2.8,8.,8.21)],i=i,closed=True)
    c.restore()
def tiny(c,x,y,j,i=GREY):
    xf(c,x,y)
    if j==0:
        disk(c,-1.,-2.,2.5,i)
        path(c,[(-8.,4.),(-4.,-1.),(-2.,2.),(2.,.0),(5.,-2.),(8.,3.3)],i=i,closed=True)
        for n in range(5):disk(c,-6.+3.*n,6.51,.7,i)
        for sign in (-1.,1.):
            for r in range(3):disk(c,(-1.+sign*(3.52+r*.51)),-5.7+r*1.91,.54,i)
    elif j==1:
        rr(c,-5.,-4.9,6.8,6.5,.4,i)
        for j in range(5):
            disk(c,-7.,-7.+j*3.1,.7,i);disk(c,-7.+j*3.1,-7.,.7,i)
        for j in range(4):disk(c,5.4,-7.+j*2.7,.7,i);disk(c,-7.+j*2.7,5.4,.7,i)
        path(c,[(1.,.0),(8.3,5.4),(4.6,5.4),(3.4,8.)],i=0xd4d4d4,closed=True)
    elif j==2:
        path(c,[(-1.7,-.3),(2.3,-4.9,7.8,-9.,7.9,-7.3),(4.15,-1.7,.8,2.1)],i=i,closed=True)
        path(c,[(-1.,2.6),(-2.87,.2,-6.,2.,-7.71,7.5),(-1.6,7.75,.65,4.7,-1.,2.6)],i=0xd7d7d7,closed=True)
    elif j==3:
        for r in range(15):rr(c,-6.8,r*.87-6.3,13.6,1.3,0.,i,r/17.)
        rr(c,-6.8,-6.7,13.6,13.61,.3,i,1.,1.1)
    elif j==4:
        disk(c,0.,0.,7.89,i,1.,1.1)
        for a in range(1,11):disk(c,0.,0.,7.-a*.633,i,.132)
    elif j==5:
        disk(c,-.86,1.,6.97,i,1.,1.21)
        disk(c,-.86,1.,5.7,i,.47)
        path(c,[(-.86,1.),(.71,-3.3),(7.7,-8.28),(7.25,-4.83)],i=LIGHT,closed=True)
    c.restore()
def base(frame=None):
    screen,c=page(frame)
    rr(c,857,43,288,732,0,EDIT)
    glyph.top(c,label);glyph.dock(c)
    return screen,c
def create(frame=None):
    screen,c=base(frame)
    label(c,'Create New Mask',876,69,16.,0xededed,'semi')
    for j,(key,(x,y)) in enumerate([('Subject',SUBJECT),('Sky',SKY),('Background',BACKDROP)]):
        rr(c,x-32,y-32,64,64,1.6,0x232323)
        rr(c,x-32,y-32,64,64,1.6,0x404040,1.,1.)
        if j==1:sky_icon(c,x,y,1.22,0x8e8e8e)
        else:subject(c,x,y,j)
        label(c,key,x,y+44.5,13.45,0xcdcdcd,'text',.5)
    rr(c,857,202,288,1.,0,0x191919)
    for j,(key,code) in enumerate([('Landscape',''),('Objects','S'),('Brush','B'),('Linear Gradient','L'),('Radial Gradient','R'),('Range','')]):
        x=887.2;y=235.+j*42.
        tiny(c,x,y,j)
        label(c,key,906.,y,14.4,0xbfbfbf)
        if code:
            rr(c,1108.1,y-10.1,20.2,20.2,1.24,0x555555,1.,.87)
            label(c,code,1118.2,y,10.48,0x969696,'text',.5)
        elif j==5:check(c,954.1,y-.6)
    rr(c,857,477.,288,1.,0,0x181818)
    path(c,[(884.4,497.2),(889.3,502.1),(884.4,507.)],1.61,0xafafaf)
    label(c,'People',905.,502.,14.5,0xbcbcbc)
    rr(c,873,553.,256,1.,0,0x434343)
    disk(c,893.,576.,8.7,0x929292,1.,1.2)
    label(c,'?',893.,576.,14.3,0x929292,'semi',.5)
    label(c,'At any time, open the Help menu',913.,575.,13.4,0x8f8f8f)
    label(c,'for tutorials and explanations',913.,595.,13.4,0x8f8f8f)
    return screen
def initial(frame=None):
    screen,c=base(frame)
    rr(c,858,43,286,136.,0,0x242424)
    rr(c,1151.,266.,49.,43.1,0.,EDIT)
    glyph.mask_icon(c,1173.,288.,0x989898)
    rr(c,1155.8,104.,34.4,34.,2.,0x414141)
    for y,x in [(114.5,1168.75),(120.87,1177.31),(127.24,1172.3)]:
        rr(c,1164.,y-1.,18.,2.,.37,LIGHT)
        disk(c,x,y,3.21,LIGHT);disk(c,x,y,1.53,EDIT)
    path(c,[(1196.,121.),(1199.9,117.),(1199.9,125.)],i=LIGHT,closed=True)
    label(c,'Edit',881.,207.,16.,LIGHT,'semi')
    for x,w,s in [(881.,39.,'Auto'),(925.,39.,'B&W'),(1082.,39.,'HDR')]:
        rr(c,x,231.,w,23.,2.,0x202020)
        rr(c,x,231.,w,23.,2.,0x464646,1.,.8)
        label(c,s,x+w*.5,242.5,12.5,LIGHT,'text',.5)
    rr(c,857.,273.,288.,1.,0.,0x191919)
    label(c,'Profile',881.,299.,13.3,GREY)
    label(c,'Adobe Standard',926.,299.,14.5,0xcacaca)
    check(c,1033.,298.)
    for j in range(4):rr(c,1109.+(j%2)*7.03,292.7+(j//2)*7.03,5.7,5.7,.21,0xc5c5c5)
    rr(c,857.,324.,288.,1.,0.,0x191919)
    check(c,881.,351.)
    label(c,'Light',900.,352.,15.,LIGHT,'semi')
    glyph.eye(c,1116.,351.,0x878787)
    for j,s in enumerate(['Exposure','Contrast','Highlights','Shadows','Whites','Blacks']):
        y=386.+j*44.5
        label(c,s,881.,y,13.9,0xc1c1c1)
        label(c,'0',1121.,y,13.65,0xa0a0a0,'text',1.)
        slider(c,882.,y+17.81,239.)
    rr(c,857.,649.,288.,1.,0.,0x1d1d1d)
    label(c,'Curve',902.,677.,14.,LIGHT,'semi')
    return screen
def cache(screen,name):
    a=screen.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
    np.save(TEX/(name+'.npy'),np.ascontiguousarray(a[:,:,:3]))
    im=Image.fromarray(a[:,:,:3]);im.thumbnail((1200,775))
    im.save(ROOT/'research'/(name+'.png'))
def active(selected,frame=None):
    screen,c,photo=desk(frame)
    veil(c,photo,selected)
    return screen
def cursor():
    screen=sk.Surface(176,216)
    c=screen.getCanvas();c.clear(0)
    pointer(c,31.,29.,2.31,angle=-6.,fill=0x131315)
    a=screen.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
    np.save(TEX/'pointer.npy',a)
def readouts(scale=1):
    screen=sk.Surface(250*13*scale,74*8*scale)
    c=screen.getCanvas();c.clear(0xff2d2d2d);c.scale(scale,scale)
    for j in range(104):
        x=j%13*250+238.;y=j//13*74+37.
        label(c,f'-{j*.01:.2f}' if j else '0',x,y,55.6,0xe5e5e5,'text',1.)
    a=screen.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
    np.save(TEX/('readout.npy' if scale==1 else 'fine-readout.npy'),np.ascontiguousarray(a[:,:,:3]))
def exposure():
    # Build every displayed histogram from the masked image at that stop.
    # Work in linear light and leave the foreground completely alone.
    pic=cv.resize(np.load(TEX/'sky-photo.npy'),(512,288),interpolation=cv.INTER_AREA)
    depth=cv.resize(np.load(TEX/'sky-range.npy'),(512,288),interpolation=cv.INTER_AREA)
    sky=(depth>10.)
    data=pic[sky].astype('f4')/255.
    decoded=np.where(data<=.04045,data/12.92,((data+.055)/1.055)**2.4)
    out=[]
    for j in range(104):
        gain=2.**(1.03-j*.01)
        radiance=decoded*gain/(1.+decoded*(gain-1.))
        spec=np.where(radiance<=.0031308,12.92*radiance,1.055*radiance**(1./2.4)-.055)
        rgb=pic.copy();rgb[sky]=np.uint8(np.round(spec*255.))
        counts=np.array([np.bincount(q,minlength=256) for q in rgb.reshape(-1,3).T])
        assert np.all(counts.sum(1)==512*288)
        profile=gaussian_filter1d(counts.astype('f4'),1.20,axis=1)
        out.append((profile/profile.max()).T)
    stack=np.ascontiguousarray(out,'f4')
    assert np.array_equal(stack[-1],np.load(TEX/'distribution.npy'))
    np.save(TEX/'profile.npy',stack)
def make_all():
    cache(initial(),'edit')
    cache(create(),'add')
    cache(active(False),'adjust')
    cache(active(True),'masked')
    cursor();readouts();exposure()
if __name__=='__main__':make_all()
