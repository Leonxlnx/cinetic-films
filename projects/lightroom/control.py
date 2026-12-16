"""Lightroom desktop masks. Coordinates trace the Select Sky reference.

All panels share a 1200 by 775 reference grid. The working photo has a
16:9 crop. The desktop workspace height and zoom follow this new image.
"""
from press import *
import buttons as glyph
from ink import rr,disk,paint,rect,line,xf,path
FACTOR=3
BOX=(858,43,286,120)
CROP=(143,98,704,396)
def label(c,s,x,y,z=15,i=0xd6d6d6,k='text',align=0.,ls=.0,o=1.):
    if not s:return
    q,w,m=shape(s,k,ls)
    xf(c,x,y,z/m);c.translate(-m*w*align,m*.328)
    c.drawPath(q,paint(i,o))
    c.restore()
def crop(c,img,x,y,w,h,dx=None,dy=None):
    if dx is None:dx=x
    if dy is None:dy=y
    c.drawImageRect(img,rect(x,y,w,h),rect(dx,dy,w,h),sk.SamplingOptions(sk.CubicResampler.Mitchell()))
def check(c,x,y,i=0xa8a8a8):
    line(c,x,y,x+3.4,y+3.4,1.3,i)
    line(c,x+3.4,y+3.4,x+7.7,y-.9,1.3,i)
def sky_icon(c,x,y,s=1.,i=0x9d9d9d):
    xf(c,x,y,s)
    rr(c,-7,-5,14,10,.4,i)
    path(c,[(-6.3,4.2),(-2.2,-1.),(.0,1.1),(2.6,-2.),(6.6,4.2)],i=0x262626,closed=True)
    disk(c,4.2,-2.61,.87,0x262626)
    for row in [-7,7]:
        for col in [-9,-6,-3,0,3,6,9]:disk(c,col,row,.7,i)
    for col in [-9,9]:
        for row in [-4,-1,2,5]:disk(c,col,row,.68,i)
    c.restore()
def slider(c,x,y,w,value=0.,active=False):
    rail=0x606060
    x0=x+w*.5
    k=x0+value*w*.5
    rr(c,x,y-.7,w,1.4,.7,rail)
    if value:rr(c,min(k,x0),y-.7,abs(k-x0),1.4,.7,0xbfbfbf)
    disk(c,k,y,9.3,0x2d2d2d)
    disk(c,k,y,7.,0x141414)
    disk(c,k,y,6.35,0xf7f7f7 if active else 0xb7b7b7)
    disk(c,k,y,4.7,0x282828)
def veil(c,photo=None,selected=False):
    depth=np.load(TEX/'sky-range.npy')
    area=cv.resize(np.float32(depth>10.),(210,118),interpolation=cv.INTER_AREA)
    data=np.ones((118,210,4),'u1')*255
    data[:,:,:3]=np.uint8(area[:,:,None]*255)
    matte=sk.Image.fromarray(data,colorType=sk.kRGBA_8888_ColorType)
    glyph.toggles(c,selected)
    rr(c,784,126,44,44,2.4,0xf7f7f7)
    rr(c,786,128,40,40,1.3,0x323232)
    c.drawImageRect(matte,rect(786,136.75,40,22.5),sk.SamplingOptions(sk.FilterMode.kLinear))
    path(c,[(785,174.8),(785,179.1),(791.7,179.1)],w=1.36,i=0xa9a9a9)
    path(c,[(790,176.1),(793,179.1),(790,182.1)],i=0xa9a9a9,closed=True)
    rr(c,795,174,33,32,3,0x242424)
    rr(c,795,174,33,32,3,0x378bff,1.,1.4)
    sky_icon(c,811.5,190,.96,0xc0c0c0)
def page(frame=None):
    x,y,w,h,scale=(0,0,1200,775,FACTOR) if frame is None else frame
    screen=sk.Surface(w*scale,h*scale);c=screen.getCanvas()
    c.clear(0xff1d1d1d);c.scale(scale,scale);c.translate(-x,-y)
    return screen,c
def desk(frame=None):
    screen,c=page(frame)
    photo=sk.Image.open(str(SRC/'select-sky-lrd.jpg'))
    rr(c,0,0,1200,43,0,0x2c2c2c)
    glyph.top(c,label)


    rr(c,857,43,288,732,0,0x2d2d2d)
    rr(c,857,42,288,226,0,0x242424)
    glyph.dock(c)
    label(c,'Sky',881,199,16.3,0xf7f7f7,'semi')
    glyph.invert(c,1072.7,199.03)
    label(c,'Invert',1091.5,199,14.4,0xbfbfbf)
    rr(c,857,227,289,.85,0,0x151515)
    glyph.bubble(c,887.8,247.31)
    label(c,'Provide feedback',903,248,13.7,0xcdcdcd)
    rr(c,857,268,289,.95,0,0x131313)
    label(c,'Mask 1',881,301,16.,0xf1f1f1,'semi')
    label(c,'Preset',1068,301,14.4,0xe4e4e4,'text')
    check(c,1116,300,0xd4d4d4)
    label(c,'Amount',881,335,13.,0x777777)
    label(c,'100',1121,335,13.,0x777777,'text',1.)
    rr(c,881,354,240,1.4,.7,0x454545)
    disk(c,1003,355,7,0x454545);disk(c,1003,355,5.6,0x2d2d2d)
    rr(c,857,382,289,.86,0,0x1d1d1d)
    check(c,881,410,0xd4d4d4)
    label(c,'Light',900,411,15.,0xdfdfdf,'semi')
    for j,key in enumerate(['Exposure','Contrast','Highlights','Shadows','Whites','Blacks']):
        y=451+j*48
        if key!='Exposure':
            label(c,key,881,y,13.35,0x9a9a9a)
            label(c,'0',1121,y,13.05,0x9b9b9b,'text',1.)
            slider(c,882,y+20,239.)
        else:
            label(c,key,881,y,13.9,0xdfdfdf)
    rr(c,857,750,289,1.,0,0x1d1d1d)
    rr(c,858,43,286,120,.0,0x242424)
    return screen,c,photo
def make():
    screen,c,photo=desk()
    slider(c,882,471,239.,-.206,True)
    label(c,'-1.03',1121,451,13.9,0xe0e0e0,'text',1.)
    board=screen.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
    np.save(TEX/'panel.npy',np.ascontiguousarray(board[:,:,:3]))
    veil(c,photo)
    board=screen.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType)
    np.save(TEX/'overlay.npy',np.ascontiguousarray(board[:,:,:3]))
    im=Image.fromarray(board[:,:,:3])
    im.thumbnail((1200,775))
    im.save(ROOT/'research/desk.png')
if __name__=='__main__':make()
