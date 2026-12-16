"""A real second change. The viewport responds to the moving browser divider.
The narrower Aster surface is tested separately with touch.
"""
from ask import *
MOBILE_CSS=(WEB_SRC/'index/src/aster.css').read_text('utf8').splitlines()
def local_tap(f):
    return ease(f,1695.,1785.,1.89)
def mobile_camera(f,v=0):
    compress=local_tap(f)
    width=mix(PW,390.,compress)
    split=DW-width
    unit=coast(f,1646.,1705.)
    z=mix(FULL[2],1.406,unit)
    mx=split+.5*width
    screen=point(FULL,MX,MY)
    dx,dy=arc(screen,(1310.,555.),unit,-7.,-17.)
    dx+=171.*compress;dy+=8.*compress
    cam=fit(mx,MY,z,dx,dy)
    radius=min(282.,width*282./PW)
    return cam,split,width,(mx,MY),radius

PUSH=(.236,.36,1.)
def change_gutter(g,ln,w,code,size,bg=.0,light=.0,col=None,emphasis=.0):
    k=g
    sw=0xf5f7f9 if not bg else blend(0xeafbf0,0xbaf1ce,light)
    k.tile(0.,-.23,w,42.5,.0,sw)
    k.tile(0.,-.12,57.,42.34,.0,0xd7f2e3 if bg else 0xf1f3f5)
    k.text(str(ln),43.,21.,16.,'mono',0x5c776a if bg else GRAY,ax=1.,track=.0)
    if bg:k.text('+',78.5,21.,20.2,'mono',0x236f42,ax=.5,track=.0)
    if code:
        if col is None:parts=inkline(code)
        else:parts=[col]*len(code)
        # A soft optical enlargement on the line that is being read.
        lift=emphasis*PUSH[0]
        if emphasis>0.:
            parts=tuple(blend(c,0x0b2056,emphasis*PUSH[1]) for c in parts)
        k.text(code,100.,29.9+.339*size*lift,size*(1.+lift),'mono',FG,track=.0,parts=parts,ax=None,ay=None)
def file_title(g,y,w,txt,plus):
    g.tile(.0,y,w,52.,8.,0xf4f4f6)
    g.symbol('1/15',20.,y+26.,17.65,0x444447)
    b=g.text(txt,39.,y+26.,17.4,'text',FG,track=-.011)
    g.text('+'+str(plus),b[2]+9.,y+26.,17.45,'text',EDIT_G,track=-.013)
    g.tile(.0,y+51.2,w,.8,.0,0xe3e4e6)
HANDLER=(1709.,1802.,.946,98.,44.)
def handler_lens(f,z):
    start,end,amplitude,offset,tilt=HANDLER
    exposure=coast(f,1667.,1777.)
    detail=coast(f,start,end)
    k=mix(z,1.472,exposure)+amplitude*detail
    return exposure,detail,k,offset*detail,486.-tilt*detail
def context_script(scene,f,s,v=0):
    cam=s.cam
    c=s.split
    x0,y0=point(cam,RAIL,HEAD)
    x1,y1=point(cam,c,DH)
    lx=point(cam,126.,0.)[0]
    z=cam[2]
    # Keep the new lines optically in view while expanding the right viewport.
    exposure,detail,k,offset,track=handler_lens(f,z)
    q=scene.ui.group(clip=(max(.0,x0),max(0.,y0),min(1920.,x1)-max(.0,x0),min(1080.,y1)-max(.0,y0)))
    gx=mix(point(FULL,126.,0.)[0],35.,coast(f,1647.,1699.))-offset
    w=(x1-gx-mix(z*54.,36.,exposure)*(1.-detail))/k
    expand=snap(f,1636.,1672.)
    opened=coast(f,1637.,1650.)
    # Unfold between the two changed file names, preserving their order.
    cy=point(cam,0.,STATUSY+68.)[1]
    ix=200.+(54.*(1.-detail))
    ln=16
    anchor=mix(cy,point(cam,0.,423.)[1],expand)
    anchor=mix(anchor,track,exposure)
    top=anchor-(52.+4.5*42.)*k*expand
    bottom=anchor+(4.5*42.)*k*expand
    if expand<1.:
        start=point(cam,0.,STATUSY+110.)[1]
        bottom=mix(start,bottom+24.*k,expand)
    pad=16.*k
    q.tile(gx-pad,top-23.,w*k+pad*2,bottom-top+104.*k,0.,SURFACE,opened)
    layer=q.group(gx,top,k,a=opened)
    file_title(layer,.0,w,'src/motion.js',8)
    file_title(layer,(bottom-top)/k,w,'src/aster.css',5)
    if expand>0.:
        h=max(1.,(bottom-top)/k-53.)
        main=layer.group(clip=(.0,52.,w,h))
        pulse=active(f,1791.,1858.,24.,16.)
        flash=align(f,1746.,1843.,-.51,1.73)
        for i in range(12,21):
            y=(anchor-top)/k+(i-ln)*42.-21.
            row=main.group(.0,y)
            code=TAP[i-1]
            over=coast(f,1711.,1770.)*(1.-coast(f,1846.,1885.))
            high=over*(.913 if i==16 else (.489 if i==17 else .0))
            core=coast(f,1735.,1807.) if i==16 else .0
            condition=PUSH[2]*active(f,1710.,1747.,19.,25.) if i==14 else .0
            change_gutter(row,i,w,code,21.6,bg=float(i>12),light=high+.32*condition,emphasis=core)
        css=layer.group(.0,(bottom-top)/k+52.,clip=(.0,(bottom-top)/k+52.,w,126.),a=expand)
        t=MOBILE_CSS
        for i,l in enumerate(t[-4:-1]):
            b=css.group(.0,42.*i)
            change_gutter(b,len(t)+i-3,w,l,21.6,bg=1.,col=0x2a4663)
    q.tile(x1-.65,y0,.65,y1-y0,.0,0xe4e5e7)
    scene.flush()

def resize_cursor(g,x,y,w,a):
    # A two-sided divider cursor. It is never the touch indicator.
    for ink,z in [(0xffffff,.112),(0x14162d,.059)]:
        k=g.group(x,y,w,a=a)
        segment(k,-.41,.0,.41,.0,z,ink)
        for sign in (-1.,1.):
            for d in (-1.,1.):segment(k,.43*sign,.0,.273*sign,.151*d,z,ink)
        for z0 in (-.058,.058):
            segment(k,z0,-.196,z0,.196,z,ink)
def click_resize(q,cam,split,f):
    if f<1603. or f>1815.:return
    first=point(FULL,253.,STATUSY+68.)
    if f<1638.:
        p=coast(f,1602.,1636.)
        x,y=arc(point(FULL,350.,628.),first,p,-38.,11.)
    else:
        p=coast(f,1638.,1683.)
        x,y=arc(first,point(cam,split,526.),p,18.,-25.)
    arrow=smooth(f,1603.,1616.)*(1.-smooth(f,1677.,1684.))
    if arrow>0.:q.pointer(x,y,65.,False,punch(f,1636.,4.,8.),arrow)
    grip=active(f,1684.,1789.,6.,20.)
    if grip>.0:
        size=69.-7.*punch(f,1694.,5.,12.)+4.*punch(f,1786.,5.,9.)
        resize_cursor(q,x,y,size,grip)
def arrange(scene,f,v=0):
    if f<1603.:return request(scene,f,v)
    q=scene.ui
    cam,split,width,mark,radius=mobile_camera(f,v)
    state=Session(cam=cam,chat=6,split=split,width=width,
                  markXY=mark,markRadius=radius,answer=smooth(f,1602.,1611.),
                  changes=smooth(f,1609.,1618.)*(1.-smooth(f,1638.,1644.)),
                  sky=.723,phase=.23,history=1.-smooth(f,1641.,1656.),
                  showTranscript=f<1658.,composerLevel=1.-smooth(f,1636.,1648.))
    desktop(scene,state)
    if f>=1636.:context_script(scene,f,state,v)
    if f>1668.:
        exposure,detail,k,offset,track=handler_lens(f,cam[2])
        x1=point(cam,split,WEB)[0]
        anchor=mix(point(cam,0.,423.)[1],track,exposure)
        z=smooth(f,1668.,1798.)
        g=coast(f,1796.,1858.)
        focus=21.-57.*PUSH[2]*active(f,1707.,1742.,19.,32.)
        scene.optics(7,(480.,anchor+focus*k,x1,.0),(43.*k,107.*k,.0,z),
                     (6.+11.*g,.0,.08+.25*g,.065+.125*g),(punch(f,1745.,41.,51.)*.43,.0,.0,.0),strength=smooth(f,1668.,1684.))
    click_resize(q,cam,split,f)
    scene.flush()
def study_mobile(scene,f):arrange(scene,f,scene.unit)
if __name__=='__main__':
    posebook(study_mobile,'mobile',[
        [1441,1506,1543,1625,1637,1644,1651,1663,1676],
        [1687,1704,1717,1734,1747,1760,1773,1790,1826]])
