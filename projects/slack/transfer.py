"""Tools for type, real print screens and the contact between scenes."""
from studio import *
from voice import say,ORANGE,AZURE,MULBERRY

def path_shift(p,x=0,y=0,z=1,zy=None):
    q=sk.Path()
    p.transform(ma(z,zy,x,y),q)
    return q

def push(c,run,ox,oy,time,inpoint,arrive,tint=INK,origin=0,tail=0,final=1,blur=0,distance=1.2):
    # Every mask follows the actual baseline and ascender.
    x=ox+run.cx
    h=run.h
    r=swing(time,inpoint,arrive,.28,1.9,3.8)
    if r<.001:return
    rise=(1-r)*h*distance
    rest=oscill(time,max(inpoint,arrive-2),10.,6.5)*tail
    with save(c):
        crop(c,ox+run.l-h*.1,oy+run.t-h*.20,run.w+h*.20,h*1.35)
        printline(c,run,x+origin*(1-r),oy+rise-rest,tint,z=final,base='baseline',blur=blur*(1-r))

def row(c,line,t,groups,schedule,x=CX,y=CY,tint=INK,accent=None):
    # All parts share a baseline; the newest term takes its own space.
    run=line.parts(*groups)
    widths=[part.r-run[0].l for part in run]
    s=0
    for j,(part,period) in enumerate(zip(run,schedule)):
        f,b,lead=period[:3]
        if not j:s=widths[0]
        else:s+=(widths[j]-widths[j-1])*ease(t,f-lead,b-2.)
    dx=x-s/2-run[0].l;dy=y-line.cy
    for j,(part,period) in enumerate(zip(run,schedule)):
        f,b,lead=period[:3]
        col=tint if accent is None else accent(j,t,tint)
        push(c,part,dx,dy,t,f,b,col,origin=period[3] if len(period)>3 else 0,tail=1.55)
    return dx,dy

def write(c,part,x,y,progress,tint,caret_tint,weight=.08,opacity=1,extra=0,front=True,edge=None):
    # Text masks and caret refer to the end of real shaped clusters.
    pos=max(0,progress)*len(part.marks)
    first=part.marks[0].dx
    if edge is None:
        if progress>=1:edge=part.width+part.size*.076
        elif pos<=0:edge=part.l
        else:
            n=int(pos)
            a=part.marks[n]
            r=pos-n
            edge=a.dx+mix(.0,a.adv,ease(r,0,.61))
    if progress>0:
        with save(c):
            if progress<1:
                crop(c,x+first-part.size*.15,y+part.t-part.size*.2,edge-first+part.size*.15,part.h+part.size*.4)
            part.draw(c,x,y,tint,'origin','baseline')
    stem=part.size*.953
    caret=x+edge+extra
    if opacity>.001 and front:
        w=weight*part.size
        box(c,caret-w/2,y-.797*part.size,w,stem,caret_tint,w*.27,opacity)
    return caret

@lru_cache(maxsize=24)
def dotscreen(tint,step=12,depth=8,flip=False,power=1,lean=1):
    '''A graduated tint that can repeat along its long axis.
    Two oblique columns make one period on the y axis.
    The transition extends from overlapping dots down to a point.
    '''
    w=(depth+3)*step
    h=4*step*15
    s,c=page(w,h,1,None)
    for col in range(depth+3):
        alpha=sat((col-1)/depth)
        r=(1-alpha)**(.77*power)
        if flip:r=1-r
        size=.65*step*r
        if size<.2:continue
        pos=col*step
        for row in range(-1,int(h/step)+2):
            x=pos+step*.5+lean*(row%4)*step*.21
            y=row*step+(col%2)*step*.37
            disc(c,x,y,size,tint)
    return s.makeImageSnapshot()

def screen(c,x,tint,pitch=11,depth=9,start=-590,end=590,z=1,angle=0,alpha=1):
    a=dotscreen(tint,pitch,depth)
    with save(c,x,0,z,angle):
        y=start/z
        while y<end/z:
            c.drawImage(a,0,y,sk.SamplingOptions(sk.FilterMode.kLinear),sk.Paint(Alphaf=alpha))
            y+=a.height()

def fillward(c,x,tint,under,focus=1.,height=H,span=1.,fine=True):
    # Roll from the right, with a precise edge and a short dot fade.
    box(c,x,-300,W+400-x,height+600,tint)
    if fine:
        k=max(.2,span)
        with save(c,x+29*k,height*.5,1,180):
            screen(c,0,tint,pitch=11,depth=10,start=-.67*height,end=.67*height,z=k,alpha=focus)

def spray(c,x1,x2,mid,ink,t,pitch=10):
    if x2<=x1:return
    start=round(x1/pitch)-3;end=round(x2/pitch)+4
    for i in range(start,end):
        x=i*pitch
        f=ease(x,x1,x1+64)*ease(x,x2,x2-140)
        for k in range(-3,4):
            h=f*(.43+.58*sin(.15*t+1.24*i)**2)
            rr=pitch*.54*h*(1-.18*abs(k))
            y=mid+k*pitch*(.64+.48*h)
            disc(c,x+(k%2)*pitch*.46,y,rr,ink)
