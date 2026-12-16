"""Run-level choreography, with a complete HarfBuzz layout under every state."""
from press import *

@lru_cache(maxsize=128)
def group(units,size,weight=460,tracking=-.018,ui=False):
    """Split only at authored unit boundaries using the final outline positions."""
    text=' '.join(units)
    if len(units)!=len(set(units)):raise ValueError('Write repeated groups as one unit.')
    whole=run(text,size,weight,tracking,ui)
    seg=[]
    first=0
    for term in units:
        # Keep punctuation as part of the word. Avoid ambiguous substring selection.
        end=first+len(term)
        p=sk.Path()
        for item in whole.clusters:
            if first<=item.start<end:p.addPath(item.path)
        if p.isEmpty():raise ValueError(term)
        l,t,r,b=p.computeTightBounds()
        seg.append(lettering.Ink(p,l,whole.baseline,r-l,term,first))
        first=end+1
    return tuple(seg)
@lru_cache(maxsize=128)
def cutout(text,word,size,weight=460,tracking=-.018):
    return run(text,size,weight,tracking).select(word)

def hue(c,ink,x,y,p,col,flare,width=1.1,a=1):
    l,t,r,b=ink.ink
    wide=(b-t)*width
    m=mix(l-wide,r+wide,p)
    shader=linear(m-wide,0,m+wide,0,[col,flare,col],[0,.58,1])
    with posed(c,x,y):draw(c,ink.path,WHITE,a,shader=shader)
def aperture(c,ink,x,y,img,box0,fill=PLUM,amount=1,opacity=1):
    with save(c):
        c.translate(x,y)
        c.clipPath(ink.path,True)
        c.drawColor(tint(fill,opacity))
        image(c,img,box0,amount*opacity)

def sentence(c,f,units,size,starts,*,x=CX,y=CY,duration=15,weight=460,track=-.018,
             col=PLUM,active=CORAL,lead=9,slot=17,mode='slit',fixed=False,
             emphasized=None,alpha=1,dim=0,tail=12,drift=(0.,0.)):
    """Make room by actual added ink lengths. Independent rise and hue intervals."""
    if f<starts[0] or alpha<=.001:return
    items=group(tuple(units),size,weight,track)
    first=items[0].ink[0]
    rights=[ink.ink[2] for ink in items]
    if len(units)!=len(starts):raise ValueError((units,starts))
    def frame_x(g):
        if fixed:return x
        right=rights[0]
        for j in range(1,len(items)):
            right+=(rights[j]-rights[j-1])*ease(g,starts[j]-lead,starts[j]-lead+slot)
        return x-(first+right)/2
    xp=frame_x(f)
    vp=velocity(frame_x,f)+drift[0]
    carrier=drift[1]
    for i,ink in enumerate(items):
        t=starts[i]
        if f<t:continue
        n=duration[i] if isinstance(duration,(list,tuple)) else duration
        p=out(f,t,t+n)
        q=ease(f,t,t+n+tail)
        l,btop,r,bbot=ink.ink
        h=bbot-btop
        use=mode[i] if isinstance(mode,(list,tuple)) else mode
        keycol=emphasized.get(i,col) if emphasized else col
        if use=='cut':
            drawcolor=keycol
        else:drawcolor=blend(active,keycol,q)
        if hypot(vp,carrier)<.8 and q>=1:
            with posed(c,xp,y):draw(c,ink.path,keycol,alpha)
            continue
        if use=='slit':
            # The next word is revealed from a local baseline with no opacity tail.
            with clipped(c,rect(xp+l-4,y+btop-10,r-l+8,h+13)):
                vy=velocity(lambda g:(1-out(g,t,t+n))*(h+4),f)
                move(c,ink,xp,y+(1-p)*(h+4),drawcolor,vx=vp,vy=vy+carrier,a=alpha)
        elif use=='upper':
            with clipped(c,rect(xp+l-5,y+btop-3,r-l+10,h+10)):
                vy=velocity(lambda g:-(1-out(g,t,t+n))*(h+4),f)
                move(c,ink,xp,y-(1-p)*(h+4),drawcolor,vx=vp,vy=vy+carrier,a=alpha)
        elif use=='wipe':
            with clipped(c,rect(xp+l-4,y+btop-6,(r-l+10)*p,h+14)):
                move(c,ink,xp,y,drawcolor,vx=vp,vy=carrier,a=alpha)
        elif use=='focus':
            move(c,ink,xp,y,drawcolor,vx=vp,vy=carrier,a=alpha*(.28+.72*p),soft=h*.085*(1-p))
        elif use=='split':
            with clipped(c,center(xp+(l+r)*.5,y+(btop+bbot)*.5,r-l+14,(h+12)*p)):
                move(c,ink,xp,y,drawcolor,vx=vp,vy=carrier,a=alpha)
        else:
            move(c,ink,xp,y,drawcolor,vx=vp,vy=carrier,a=alpha)

def drop(c,v,ink,x,y,col=PLUM,dir=1,a=1,vx=0):
    """Vertical exchange under one real baseline."""
    l,t,r,b=ink.ink
    h=b-t
    with clipped(c,rect(x+l-5,y+t-3,r-l+10,h+6)):
        move(c,ink,x,y+dir*v*(h+5),col,a=a,vx=vx)
def stack(c,f,lo,hi,first,second,x,y,size,weight=460,col=PLUM,next_col=PLUM,track=-.018):
    """Exchange two complete phrases using a shared axis in their visible bounds."""
    v=run(first,size,weight,track);w=run(second,size,weight,track)
    strip=max(inkdim(v)[1],inkdim(w)[1])+14
    p=ease(f,lo,hi)
    def shift(a):return ease(a,lo,hi)*strip
    vy=-velocity(shift,f)
    with clipped(c,center(x,y,W,strip)):
        if p<.92:move(c,v,x,y-p*strip,col,vy=vy,a=1-ease(p,.69,.92))
        if p>.06:move(c,w,x,y+(1-p)*strip,next_col,vy=vy,a=ease(p,.06,.22))
def fold_matrix(x0,y0,z0,yaw=0,pitch=0,roll=0,fl=1760):
    """Pin a local sheet at the lens center, positive z receding."""
    a,b,d=math.radians(yaw),math.radians(pitch),math.radians(roll)
    # First pitch around local x, then yaw around y, then rotate in the image.
    ux=cos(a)*cos(d)
    uy=cos(a)*sin(d)
    uz=-sin(a)
    vx=sin(a)*sin(b)*cos(d)-cos(b)*sin(d)
    vy=sin(a)*sin(b)*sin(d)+cos(b)*cos(d)
    vz=cos(a)*sin(b)
    return sk.Matrix.MakeAll(ux+x0*uz/fl,vx+x0*vz/fl,x0*(1+z0/fl),
                 uy+y0*uz/fl,vy+y0*vz/fl,y0*(1+z0/fl),
                 uz/fl,vz/fl,1+z0/fl)

