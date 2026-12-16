"""Artwork for Windy!, printed on the proof, the jacket and the Notion entry.
All paths are reconstructed at each requested resolution. No video frames are traced.
"""
from book import *
import taro

def wordmark(c,rough_print=False):
    x=62.;y=135.
    glyphs='Windy!'
    size=141.
    for i,k in enumerate(glyphs):
        w=width(k,size,FAT,-.02)
        angle=[-6,-3,-5,2,-2,7][i]
        dy=[13,-3,1,-2,0,-13][i]
        txt(c,k,x+w*.50,y+dy,size,INK,FAT,-.02,.5,angle=angle)
        x+=w-.024*size
    if not rough_print:
        nib(c,'M 70 243 C 115 207 239 223 280 201 M 88 261 Q 135 235 198 239',4.4,PULP,.63)
        nib(c,'M 260 219 L 277 213',3.,PULP,.7)

def beagle(c,phase=0.,head_angle=-13.5):
    """The same dog rig as in the puppet theatre, with all joints flattened onto one page."""
    q=2*pi*phase
    xf(c,-137,-16,1,7)
    taro.tail(c);c.restore()
    for i in [3,1]:taro.limb(c,i,phase,1.)
    xf(c,53,-85,1,1)
    taro.flag(c);c.restore()
    taro.coat(c)
    for i in [2,0]:taro.limb(c,i,phase,1.)
    taro.collar(c)
    xf(c,138,-24,1,27)
    taro.tag(c);c.restore()
    xf(c,126,-95,1,head_angle)
    taro.head(c);taro.eyes(c)
    xf(c,-23,-53,1,13)
    taro.ear(c);c.restore()
    c.restore()
def tiny_sun(c,base=False):
    d='M 260 4 L 516 205 L 260 656 L 4 205Z'
    c.save()
    c.clipPath(trace(d),doAntiAlias=True)
    if base:
        daub(c,d,0xF5F0DC,.45)
        for i in [-2,1]:
            xf(c,i,-i,1)
            nib(c,'M 261 0 L 259 660 M 4 205 Q 274 198 516 209',1.8,0x968B70,1.4)
            c.restore()
        oval(c,260,261,123,123,0xF8F3DE)
        for i in [1,2]:c.drawCircle(259+i,260-i,114+i,paint(0xACA48B,.89,2.1))
        nib(c,'M 212 264 Q 246 306 296 259',4,0x847C67,.93)
        for x in [220,268]:oval(c,x,234+(x==220)*4,7,13,0x948A73)
    else:print_sail(c)
    c.restore()
    nib(c,d,4.7,0x867D6E if base else 0xD66922,.5)
def sketch(c,final=False,objects=True):
    """The full-bleed illustration. Registration moves are always done in jacket coordinates."""
    rr(c,0,0,800,940,0,0xA4DBE8 if final else PULP)
    if final:
        daub(c,'M -8 744 Q 250 605 455 733 Q 682 669 799 723 L 800 952 L 0 960Z',0x7DAA58,1.2)
        daub(c,'M -8 813 Q 366 745 456 810 Q 598 719 806 789 L 801 952 L -5 960Z',0x28594B,1.2)
        daub(c,'M 525 78 Q 578 38 620 68 Q 648 -7 712 59 Q 744 60 751 79Z',CLOUD)
        daub(c,'M 88 364 Q 113 318 169 339 Q 206 277 258 334 Q 281 316 311 364Z',CLOUD)
        daub(c,'M 704 481 Q 728 449 742 459 Q 768 424 801 458 L 801 482Z',CLOUD)
        for x,y in [(86,783),(497,765),(627,730),(707,709)]:
            line(c,x,y,x-4,y-42,5.,PINE)
            xf(c,x-4,y-42)
            for i in range(6):
                c.rotate(60);oval(c,0,-13,7,10,BONE if x%2 else PERSIMMON)
            disk(c,0,0,7,SUN)
            c.restore()
        for x,y,a in [(322,286,-10),(367,312,9),(408,267,-14)]:
            xf(c,x,y,1,a)
            nib(c,'M -17 -7 Q -3 -5 0 4 Q 8 -8 18 -6',3.3,INK,.33)
            c.restore()
        txt(c,'A windy day with Taro',406,875,41,PULP,SERIF,-.026)
    else:
        for i in [-3.,1.,3.]:
            xf(c,i,i*.8,1)
            nib(c,'M 64 746 Q 278 620 464 761 Q 658 692 747 739',1.6,0xA9A392,.78)
            c.restore()
        nib(c,'M 183 827 L 575 804 M 177 831 L 637 826 M 276 853 L 473 842',2.,0x969185)
        nib(c,'M 47 28 L 47 75 M 27 52 L 73 52 M 729 886 L 778 886 M 756 866 L 756 903',1.8,0x9D9D96)
        nib(c,'M 101 368 Q 119 322 162 339 Q 204 294 248 334 Q 276 319 303 359Z',2.,0xABA391,.99)
        for j in range(8):
            line(c,114+j*16,355,131+j*16,342,1.6,0xB6AF99)
    daub(c,'M 25 -15 L 29 -15 L 32 960 L 21 960 Z',0x151414,.23,0,.24)
    rr(c,34,0,4,962,0,W,.32)
    wordmark(c,not final)
    if not objects:return
    # The line has four exact landmarks: jaw, knot, kite corner and end of the bow.
    xf(c,258,603,.752,-8)
    beagle(c,phase=.008,head_angle=-11.5)
    c.restore()
    ink=INK if final else 0x877F69
    nib(c,'M 401 508 C 532 447 468 334 519 194',2.8,ink,.2)
    nib(c,'M 521 438 C 564 483 509 540 568 569 Q 598 589 573 646',2.65,ink,.2)
    for j,(x,y,angle) in enumerate([(536,476,10),(535,524,-12),(565,567,42),(584,610,-13)]):
        xf(c,x,y,.47,angle);c.translate(-70,-39)
        if final:ribbons(c,[0,2,1,0][j])
        else:nib(c,'M 0 13 L 135 71 L 132 10 L 4 68Z',3.8,ink,.84)
        c.restore()
    xf(c,609,274,.477,28)
    c.translate(-260,-261)
    tiny_sun(c,not final)
    c.restore()

def card_art(c,done,marks=True):
    c.save()
    c.clipRect(rect(0,0,800,940))
    sketch(c,done)
    if marks and not done:
        for p,q in [((309,420),(296,388)),((339,414),(338,379)),((366,415),(381,383))]:
            line(c,*p,*q,4.1,PERSIMMON)
    rr(c,0,0,16,940,0,ULTRA)
    c.restore()
PROOF_SCALE=2.8
def print_art(s,done=True,marks=True):
    return s.plate(('jacket',done,marks),800,940,lambda c:card_art(c,done,marks),scale=PROOF_SCALE if s.high else 1.6)
def iso(n,t=1.):return np.linspace(0,t,n,dtype='f4')

def leaf(s,p,turn,x=0,y=0,z=0,w=800,h=940,lit=1.,skew=.19):
    """Developable leaf folded around a moving diagonal axis.
    Along-axis distance is unchanged. Across the axis the sheet follows a circular
    arc then a reversed tangent, so neither the printed cover nor the page stretches.
    """
    if turn<=.00001:
        s.card(p,x,y,z,w,h,lit=lit)
        return
    if turn>=.9999:return
    uv=grid_uv(156,73) if s.high else grid_uv(84,39)
    u=uv[:,:,0];v0=uv[:,:,1]
    normal=skew*sin(pi*turn)
    rad=w*(.067+.034*sin(pi*turn))
    R=rad*pi
    # A skewed, moving fold. Hold the inner edge under the paper block.
    A=(w*(.54-1.24*turn)-.04*w*turn)
    a=np.arctan(normal)
    U=cos(a)*(u-.5)*w+sin(a)*(v0-.5)*h
    V=-sin(a)*(u-.5)*w+cos(a)*(v0-.5)*h
    strip=U-A
    angle=np.clip(strip/rad,0.,pi)
    across=np.where(strip<=0,U,A+rad*np.sin(angle)-np.maximum(strip-R,0.))
    zoom_out=arrival(turn,.44,1.,2.)
    U2=across-w*.61*zoom_out
    X=U2*cos(a)-V*sin(a)
    Y=U2*sin(a)+V*cos(a)-h*.23*zoom_out
    Z=rad*(1-np.cos(angle))+z+zoom_out*130
    s.mesh(np.dstack((X+x,Y+y,Z)),p,back=True,lit=lit)
def jacket_prop(s,done=False,turn=0.,marks=True,lit=1.):
    p=print_art(s,done,marks)
    base=print_art(s,True) if turn else None
    s.card(None,0.,0.,-58.,802.,944.,color=0x143772)
    for j in range(9):
        x=4.5-2.2*sin(1.7*j)
        s.card(None,x,0.,-51.+j*5.6,787.,932.+3.*sin(j),color=[0xDECFAD,0xFDF8E9,0xECE2C7][j%3],cast=(j==8))
    # A continuous blue spine and a tightly controlled top board.
    s.card(None,-392,0,-9,21,940,color=ULTRA)
    s.card(None,0,0,-4,798,938,color=0x1B3154)
    if base:s.card(base)
    leaf(s,p,turn,z=3. if base else 0.,lit=lit)
def test():
    for done in [False,True]:
        z=1.1;c=sk.Surface(880,1034);a=c.getCanvas();a.scale(z,z);card_art(a,done)
        c.makeImageSnapshot().save(str(HERE/'prev'/('cover'+str(int(done))+'.png')),sk.kPNG)
if __name__=='__main__':test()

