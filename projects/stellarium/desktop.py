"""Reconstruction of the English, full-screen 26.3 desktop controls.
The toolbar uses the official high-resolution icons. The F5 dialog is drawn
with outline type from the public 26.3 UI description and user guide.
"""
from design import *
from window import BARS,ACTIVE,SIDEBAR
DIALOG=(230.,168.,840.,180.)
DATE_X=(96.,257.,372.,492.,632.,772.)
ARROW=(52.,462.)
YEAR=(326.,334.)
CLOSE=(1052.,187.)
BASE=104
BOTTOM=982
TOOL=76
PITCH=12
FOV=1.72
def tool_layout():
    x=BASE
    for group in BARS:
        for i,k in enumerate(group):
            region='Single' if len(group)==1 else 'Left' if i==0 else 'Right' if i==len(group)-1 else 'Middle'
            yield k,x,region
            x+=TOOL
        x+=PITCH
SPOTS={name:(x+38.,BOTTOM+38.) for name,x,_ in tool_layout()}
FORWARD=SPOTS['TimeForward']
REWIND=SPOTS['TimeRewind']
EXIT=SPOTS['Quit']
def pixel(s):
    return s.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
def gradient(c,x,y,w,h,start,end):
    p=sk.Paint(AntiAlias=True)
    p.setShader(sk.GradientShader.MakeLinear([(x,y),(x,y+h)],[g.color(start),g.color(end)]))
    c.drawRect(g.rect(x,y,w,h),p)
def icon(c,key,x,y,size,opacity=1.):
    g.blit(c,sk.Image.open(str(A/'icons'/(key+'.png'))),x,y,size,size,opacity)
def text(c,name,x,y,em,color=0xE2E5E8,weight=460,anchor=.5):
    q,adv,m=g.shape(name,'DM'+str(weight),-.008)
    g.xf(c,x,y,em/m)
    c.translate(-m*adv*anchor,.349*m)
    c.drawPath(q,g.paint(color))
    c.restore()
def panel():
    s,c=paper(840,180,4)
    gradient(c,0,0,840,180,0x2F3640,0x202327)
    gradient(c,0,0,840,38,0x303943,0x272D36)
    text(c,'Date and Time',420,19,23,0xD5D9DD,550)
    g.rr(c,811,7,23,23,3,0x363D45)
    g.line(c,815,12,830,27,2.1,0xE1E3E5)
    g.line(c,815,27,830,12,2.1,0xE1E3E5)
    g.rr(c,0,38,278,75,14,0x4C515B)
    text(c,'Date and Time',139,63,23,0xEBEDF2,540)
    text(c,'Julian Day',423,63,23,0xD8DEE8,520)
    gradient(c,0,89,840,91,0xEBEFF9,0xD2D6E0)
    gradient(c,419,89,10,91,0x434851,0x282E37)
    for x in DATE_X:
        g.path(c,[(x-7,104),(x,97),(x+7,104)],i=0x9CA1A8,closed=True)
        g.path(c,[(x-7,162),(x,169),(x+7,162)],i=0x92979E,closed=True)
    for x in (196,316):g.line(c,x-8,134,x+8,134,2.1,0x161C27)
    for x in (562,702):
        for y in (126,141):g.disk(c,x,y,2.2,0x161C27)
    return pixel(s)
def bar():
    s,c=paper(1640,194,3)
    c.translate(0,-886)
    g.rr(c,-8,921,1640,196,11,0x38383B,.2)
    g.rr(c,-8,921,1640,196,11,0xB3B3B3,.5,1.4)
    for k,x,region in tool_layout():
        icon(c,'btbg'+region,x,BOTTOM,TOOL)
        if k.startswith('Time'):continue
        name='btQuit' if k=='Quit' else 'bt'+k+('-on' if k in ACTIVE else '-off')
        icon(c,name,x,BOTTOM,TOOL)
    text(c,'Earth, Dallas, 139 m',114.,950.,27,g.W,475,0.)
    text(c,'FOV 1.72°',765.,950.,27,g.W,475,0.)
    text(c,'60 FPS',956.,950.,27,g.W,475,0.)
    return pixel(s)
def side():
    s,c=paper(104,792,3)
    c.translate(0,-288)
    g.rr(c,-18,295,119,671,12,0x38383B,.2)
    g.rr(c,-18,295,119,671,12,0xB3B3B3,.5,1.4)
    for j,k in enumerate(SIDEBAR):
        if k=='Time':continue
        icon(c,'bbt'+k+'-off',7.,309.+108.*j,90)
    return pixel(s)
def choices():
    s,c=paper(12*160,160)
    keys=[]
    for k in ('TimeRewind','TimeRealtime','TimeNow','TimeForward'):
        keys.extend(['bt'+k+'-'+state for state in ('off','on')])
    keys+=['btTimePause-on','bbtTime-off','bbtTime-on','miscGlow32x32']
    for j,k in enumerate(keys):icon(c,k,160.*j,0.,160.)
    return pixel(s)
def numbers():
    s,c=paper(16*32,48,5)
    for j,d in enumerate('0123456789-: /.'):
        text(c,d,j*32.+16.,24.,32.,g.W,500)
    return pixel(s)[:,:,3].copy()
def tips():
    s,c=paper(396,3*44,4)
    for j,v in enumerate(['Date/time window  [F5]','Increase time speed  [L]','Decrease time speed  [J]']):
        text(c,v,2.,22.+j*44.,27,g.W,480,0.)
    return pixel(s)[:,:,3].copy()
def pointer():
    s,c=paper(72,88,4)
    q=sk.Path().moveTo(13,10).lineTo(13,65).lineTo(27,52).lineTo(36,74).lineTo(45,70).lineTo(36,49).lineTo(54,49).close()
    c.save();c.translate(1,2.8)
    c.drawPath(q,g.paint(0x040411,.33,5,2.8));c.restore()
    c.drawPath(q,g.paint(0x080D17,1.,4.7))
    c.drawPath(q,g.paint(g.W))
    return pixel(s)
def atlas(key='u1'):
    cache=C/(key+'-gui.npz')
    if not cache.exists():
        np.savez(cache,dialog=panel(),controls=bar(),sidebar=side(),options=choices(),numerals=numbers(),
                 legends=tips(),cursor=pointer())
    return np.load(cache)
if __name__=='__main__':
    print(SPOTS)
    with atlas() as a:
        for k in a:
            print(k,a[k].shape)
            if k in ('controls','dialog','sidebar'):
                im=cv.cvtColor(a[k],cv.COLOR_RGBA2BGRA)
                im=cv.resize(im,None,fx=1./3,fy=1./3,interpolation=cv.INTER_AREA)
                cv.imwrite(str(V/(k+'.png')),im)

