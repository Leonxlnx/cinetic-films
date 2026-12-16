"""Turn 'call' into 'channel' inside the sentence.

The original a stays almost perfectly put. A short move of c opens the h.
The penultimate l is the downstroke of the first n. The last l travels
along its own baseline to open the other n and the e. All ink positions
are taken from the same shaped runs used by the adjacent shots.
"""
from studio import *
import math
from opening import PULP,VIOLET,plan,new_lines
from voice import AZURE,ORANGE,foil

PAST=plan()[2]
NEXT=new_lines()[2]
A=PAST.text.index('call')
B=NEXT.text.index('channel')
old=PAST.span(0,A-1)
new=NEXT.span(0,B-1)
p0=(CX-PAST.cx,CY-PAST.cy)
p1=(CX-NEXT.cx,CY-NEXT.cy)
assert PAST.text[A:]=='call' and NEXT.text[B:]=='channel.'

@lru_cache(maxsize=32)
def a(i):return PAST.span(A+i,A+i+1)
@lru_cache(maxsize=32)
def b(i):return NEXT.span(B+i,B+i+1)

def location(t,i,j):
    k=swing(t,280.5,297.,.464,2.13,2.49)
    h=k
    if j==6:h=swing(t,280.,293.,.446,1.98,2.31)
    if j==0:h=swing(t,280.,293.,.473,2.12,2.08)
    x=mix(p0[0]+a(i).cx,p1[0]+b(j).cx,h)
    y=mix(p0[1],p1[1],k)
    z=mix(1.,NEXT.size/PAST.size,k)
    return x,y,z

def imprint(c,t,idx,left,right,base,from_down=True):
    char=b(idx)
    delay=(0.,283.3,0.,0.,284.4,287.3,0.,291.)[idx]
    ink=out(t,delay,delay+(6.6 if idx==5 else 7.86),2.29)
    gap=max(0.,right-left)
    if gap<.21 or ink<.001:return
    # Stay within the opening including overshoots, even at subframe times.
    advance=min(ink,gap/(char.w+1.4))
    center=p1[0]+char.cx
    x=min(right-char.w*.5*advance,max(left+char.w*.5*advance,center))
    offset=(char.h+8.)*(1.-ink)*(.086 if from_down else -.086)
    color=blend(0x075EB6 if idx in (1,5) else 0xC62859,VIOLET,ink)
    with save(c,x,base,advance,0,zy=.84+.16*ink):
        crop(c,-char.w*.52-1.,char.t-1.,char.w*1.04+2.,char.h+2.,0,False)
        char.draw(c,-char.cx,offset,color,'origin','baseline')

def stem_to_arch(c,g,x,y,width,height,k):
    # The contour's shoulder and its inner boundary start coincident at the
    # right edge of l. At full extension this is the shaped n point for point.
    path=sk.Path()
    pointlist=list(g.path)
    outer=pointlist[2][1][-1]
    wall=outer.x()-g.l
    roof=-outer.y()
    for verb,pts in pointlist:
        if verb==sk.Path.kClose_Verb:
            path.close()
            continue
        moved=[]
        for pt in pts:
            px=pt.x()-g.l
            py=pt.y()
            left=width if px>.01 else 0.
            moved.append((x+mix(left,px,k),y+mix(py*height/roof,py,k)))
        if verb==sk.Path.kMove_Verb:path.moveTo(*moved[-1])
        elif verb==sk.Path.kLine_Verb:path.lineTo(*moved[-1])
        elif verb==sk.Path.kQuad_Verb:path.quadTo(*moved[-2],*moved[-1])
        elif verb==sk.Path.kCubic_Verb:path.cubicTo(*moved[-3],*moved[-2],*moved[-1])
        else:raise ValueError(verb)
    mark(c,path,VIOLET)

def suffix(c,t):
    # Three letters remain live throughout this part of the transfer.
    q=out(t,282.,296.,2.05)
    lead={}
    for i,j in [(0,0),(1,2),(3,6)]:
        x,y,z=location(t,i,j)
        word=a(i)
        printline(c,word,x,y,VIOLET,z=z,base='baseline')
        lead[j]=(x-z*word.w*.5,x+z*word.w*.5)
    x,y,z=location(t,2,3)
    stem=a(2)
    incoming=b(3)
    k=swing(t,282.7,292.,.438,2.16,2.37)
    pin=mix(p0[0]+stem.l,p1[0]+incoming.l,k)
    w=stem.w*z
    bottom=y
    h=mix(stem.h*z,incoming.h,k)
    extent=pin+w+(incoming.w-w)*k
    stem_to_arch(c,incoming,pin,bottom,w,stem.h*z,k)
    imprint(c,t,1,lead[0][1]+4.,lead[2][0]-4.,y,True)
    # Reveal space for the second n first, then the e and the full stop.
    nend=p1[0]+b(4).r
    finite=lead[6][0]-5.
    imprint(c,t,4,extent+6.6,min(nend+3.,finite),y,False)
    imprint(c,t,5,nend+4.,finite,y,True)
    if t>=293.:
        b(7).draw(c,p1[0],y,VIOLET,'origin','baseline')

def aperture(t,xx):
    # Turn at a shallow angle, starting at 'right', finishing beside c.
    return ease(t,280.+(xx-350.)*.0098,288.5+(xx-350.)*.0098)

def prefix(c,t,take=0):
    left_new=p1[0]+new.l
    left_old=p0[0]+old.l
    cx,_,z=location(t,0,0)
    right=cx-z*a(0).w*.5
    slide=min(0.,right-17.-(p0[0]+old.r))
    if take==2:
        # The old clause clears above a common edge and the new line follows.
        exit=swing(t,280.,288.7,.64,2.16,1.72)
        entry=swing(t,283.,296.,.419,1.89,2.62)
        if exit<.999:
            with save(c):
                crop(c,200.,475.,1160.,163.,0,False)
                old.draw(c,p0[0]+slide,p0[1]-135.*exit,VIOLET,'origin','baseline')
        for idx,g in enumerate(NEXT.parts('right','in your','channel.')):
            if idx==2:break
            wait=idx*3.1
            q=swing(t,281.6+wait,293.4+wait,.381,1.76,2.26)
            if q>.001:
                with save(c):
                    crop(c,p1[0]+g.l-2.,438.,g.w+4.,173.,0,False)
                    dy=(1.-q)*148.
                    dx=(1.-q)*.043*g.w
                    g.draw(c,p1[0]-dx,p1[1]+dy,blend(0x0C6CC3,VIOLET,q),'origin','baseline')
        return
    if take==1:
        sweep=swing(t,280.,294.,.49,1.71,2.2)
        edge=320.+818.*sweep
        with save(c):
            if edge<right-3.:
                crop(c,edge+3.,441.,right-edge-3.,214.,0,False)
                old.draw(c,p0[0]+slide,p0[1],VIOLET,'origin','baseline')
        with save(c):
            crop(c,310.,441.,max(1.,edge-313.),214.,0,False)
            new.draw(c,*p1,VIOLET,'origin','baseline')
        if .007<sweep<.99:
            for i in range(-2,3):
                x=edge+14.*i
                ht=73.*(1.-abs(i)/2.8)*math.sin(sweep*math.pi)**.49
                with save(c):
                    crop(c,315.,421.,right-321.,240.,0,False)
                    foil(c,x,CY,ht,8.,0x247ADA if i%2 else 0xD43E51,1,.92,PULP)
        return
    for incoming in (False,True):
        group=NEXT if incoming else PAST
        ox,oy=p1 if incoming else p0
        count=B-1 if incoming else A-1
        for i in range(count):
            if group.text[i]==' ':continue
            g=group.span(i,i+1)
            k=aperture(t,ox+g.cx)
            if (not incoming and k>.997) or (incoming and k<.003):continue
            f=k if incoming else 1.-k
            # Keep each piece inside its own standing area. The common seam
            # underneath the baseline passes left to right with the syllables.
            if incoming:
                gate_y=CY+79.-158.*k
                top=gate_y
                low=CY+83.
                offset=84.*(1.-f)
                letter_x=ox+g.cx
                ink=blend(0x0B66A2,VIOLET,f)
            else:
                gate_y=CY+79.-158.*k
                top=CY-83.
                low=gate_y
                offset=-84.*(1.-f)
                letter_x=ox+g.cx+slide
                ink=VIOLET
            with save(c):
                crop(c,letter_x-g.w*.5-2.,top,g.w+4.,max(.01,low-top),0,False)
                printline(c,g,letter_x,oy+offset,ink,z=1.,base='baseline',blur=1.43*sin(f*math.pi))

def link(c,t,take=0):
    if t<280.:
        PAST.draw(c,CX,CY,VIOLET)
        return
    if t>=298.:
        NEXT.draw(c,CX,CY,VIOLET)
        return
    prefix(c,t,take)
    suffix(c,t)
