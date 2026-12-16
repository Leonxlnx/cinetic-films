"""A speaking stroke.

A vertical strip scans typeset ink. With no pressure it lies in the letter.
Raised plates gather connected pieces at their moving centers; counterspaces
grow where the actual intervals in each glyph separate. Individual positions
also provide the registration for the sound design.
"""
from studio import *

@lru_cache(maxsize=42)
def rake(word,step=12):
    extra=4
    w=ceil(word.w)+extra*2;h=ceil(word.h)+extra*2
    ss=sk.Surface(w,h)
    c=ss.getCanvas();c.clear(sk.ColorBLACK)
    word.draw(c,extra,extra,WHITE,'left','top')
    a=np.asarray(ss.makeImageSnapshot())[:,:,0]>128
    tracks=[]
    n=int(.5*word.w/step)+1
    for j in range(-n,n+1):
        x=j*step
        xx=round(x+word.w*.5)+extra
        p=[]
        if 0<=xx<w:
            v=np.r_[False,a[:,xx],False]
            yy=np.nonzero(v[1:]!=v[:-1])[0]-extra-.5*word.h
            p=list(zip(yy[0::2],yy[1::2]))
        tracks.append((x,p))
    return tracks

def syllable(d,f,variant=0):
    # A voiced fundamental, two resonant bursts and a shorter aspirated release.
    tip=sin(d*.034+f*.23)
    a=1.1*bump((d-(174+21*sin(f*.25)))/84.)
    b=.63*bump((d-(435-40*cos(f*.17+variant)))/94.)
    r=.18*bump((d-625)/76.)
    head=.43*(.5+.5*cos(.021*d-f*.25))**1.7
    return (.1+head+a+b+r)*(.66+.24*tip**2+.10*sin(.068*d+f*.17))

def headroom(d,f,v):
    return min(1.,syllable(abs(d),f,v))

def print_plate(c,x,top,end,step,amp,phase,paint_color,paper=PURPLE,power=0,mode=0):
    h=end-top
    if h<.3:return
    r=min(h/2, step*.5)
    w=step*(.98-.31*amp)
    r=min(r,w*.5)
    if mode==1:
        box(c,x-w/2,top,w,h,paint_color,min(r,.7+.92*r*amp))
        if amp>.03 and h>6:
            u=min(h*.5,12+amp*31)
            line(c,(x-.19*w,top+.5*w),(x-.19*w,top+max(w*.5,u)),paper,max(1,w*.15),amp*.65)
            if amp>.38 and h>22:
                disc(c,x,end-w*.55,w*.21,paper,.54*amp)
    elif mode==0:
        q=sk.Path()
        t=amp*phase*.78*w
        x1=x-w/2; x2=x+w/2
        q.moveTo(x1,top+r)
        q.quadTo(x1,top,x1+r,top)
        q.lineTo(x2-r,top)
        q.quadTo(x2,top,x2,top+r)
        q.cubicTo(x2,top+h*.39,x2+t,top+h*.6,x2+t,end-r)
        q.quadTo(x2+t,end,x2+t-r,end)
        q.lineTo(x1+t+r,end)
        q.quadTo(x1+t,end,x1+t,end-r)
        q.cubicTo(x1+t,top+h*.59,x1,top+h*.4,x1,top+r)
        q.close()
        if amp>.05:
            # One lit ridge, a core and a narrow shadow at the curved return.
            dark=blend(paint_color,paper,power*.53)
            light=blend(paint_color,WHITE,power*.56)
            shader=linear((x1,top),(x2,top-t*w/max(1,h)),[dark,paint_color,light,paint_color,dark],[0,.14,.29,.57,1.])
            mark(c,q,shader)
        else:mark(c,q,paint_color)
    else:
        rr=min(r,1.5+amp*r*.82)
        box(c,x-w*.5,top,w,h,paint_color,rr)
        if amp>.07:
            a=.57*amp
            pitch=max(2.2,step*.185)
            r0=pitch*.36
            n=min(26,int((h-step)/(pitch*1.72)))
            for i in range(n):
                y=end-step*.46-pitch*1.4*i
                for j in (-1,0,1):
                    disc(c,x+j*pitch,y+(abs(j)%2)*pitch*.5,r0*(1-i/max(n,1))**.45,paper,a)

def raised(c,word,t,cycles,*,color_set=(GOLD,TOMATO,BERRY,PURPLE),tint=INK,step=14,
           distance=830,base=0,style=0,field=PAPER,gain=275,voice=1,fadeout=1):
    '''cycles: contour reveal phase, zero before type and one after.'''
    width=word.w
    left=-width*.5
    a=width*.48
    front=mix(-a-280,a+365,cycles)
    at=front-256
    if at>left-2:
        with save(c):
            crop(c,left-20,-500,min(width+40,at-left+20),1000,0,False)
            word.draw(c,0,0,tint)
    if cycles>=1 and fadeout<=0:return
    things=rake(word,step)
    n=len(things)//2
    k=int(distance/step)
    for j in range(-k,k+1):
        x=j*step
        lock=ease(front-x,0,154)
        if abs(j)<=n:
            _,pieces=things[j+n]
        else:
            pieces=None
        if pieces is not None and x<at-step*.5:continue
        side=(1 if j>0 else 0)
        if pieces is None:
            lock=1-fadeout
        radius=abs(x)
        tip=sat((distance-radius)/(distance*.185))
        f=cycles*6+t
        lobe=headroom(x+side*83,f,j>=0)
        dy=(.72*(1+sin(.019*x+.26*t))+.22*cos(.075*x))*14*voice
        half=tip*(14+gain*lobe)*voice
        if pieces is not None:half*=min(1.05,1+sin(j)*.04)
        p=.2*sin(j*.7+f*.35)
        tone=stops(.94*(.5+.32*sin(x*.016-f*.09)+.16*cos(j*.24))+.04,color_set)
        if not pieces:
            if lock<1:
                if pieces is not None and at<x:lock=max(lock,1-ease(x,at,at+58))
                h=half*(1-lock)
                print_plate(c,x,dy-h,dy+h,step,1,p,tone,field,.62,style)
            continue
        if lock>.998:
            # Use real outlines as soon as the last gap in a strip closes.
            with save(c):
                edge=max(at,x-step/2)
                crop(c,edge,-500,x+step/2+.03-edge,1000,0,False)
                word.draw(c,0,0,tint)
            continue
        if lock<=.001:
            print_plate(c,x,dy-half,dy+half,step,1,p,tone,field,.68,style)
            continue
        # The piece lengths are the bank of an advancing imprint.
        # Going from the whole sound to ink conserves the order of the holes.
        total=sum(b-a for a,b in pieces)
        prefix=0.
        for aa,bb in pieces:
            aa1=mix(dy-half+2*half*prefix/total,aa,lock)
            prefix+=bb-aa
            bb1=mix(dy-half+2*half*prefix/total,bb,lock)
            print_plate(c,x,aa1,bb1,step,1-lock,p,blend(tone,tint,lock**1.6),field,.74*(1-lock),style)

def specimen():
    s,c=page(3840,1080*3,.385,PAPER)
    for i,(fam,w,tint,bg,cols,snap) in enumerate((
        ('onest',535,INK,PAPER,(PURPLE,BERRY,TOMATO,GOLD),16),
        ('plusjakartasans',521,PAPER,INK,(SKY,0x5983EA,PINK,TOMATO),20),
        ('hankengrotesk',545,0x351235,0xFFE5AB,(0x372239,0x70407C,0xE34070,0xF57B42),14))):
        word=title('Talk',312,w,fam,-.031)
        for j,r in enumerate([.52,1.]):
            with save(c,CX+1920*j,CY+1080*i):
                box(c,-CX,-CY,W,H,bg)
                raised(c,word,8.5,r,color_set=cols,tint=tint,step=snap,distance=870,style=i,
                       field=bg,gain=216,fadeout=mix(1,.75,j))
    export(s,D/'cache'/'first-impression.png')
if __name__=='__main__':specimen()
