"""A sonogram becoming ink. The two endpoints are measured material.

At each column, split a vertical run of the recording into the exact number
of dark spans in the glyph above. Transport these contiguous intervals to
their new heights and open the counters. Adjacent columns complete a few
frames apart. The final drawn glyph is the true unmodified outline.
"""
from press import *
import cut
import soundfile as sf
from functools import lru_cache

@lru_cache(maxsize=1)
def take():
    v,rate=sf.read(BUILD/'take.wav',dtype='float32')
    assert len(v)==cut.duration(cut.FULL)*cut.SPF and rate==cut.SR
    return v

@lru_cache(maxsize=64)
def sample_order(order):
    return np.concatenate([take()[cut.TAKES[k].a*cut.SPF:cut.TAKES[k].b*cut.SPF] for k in order])

@lru_cache(maxsize=128)
def amplitudes(order,n):
    x=sample_order(order)
    i=np.rint(np.linspace(0,len(x),n+1)).astype('i')
    i[-1]=len(x)
    peak=np.maximum.reduceat(np.abs(x),i[:-1])
    energy=np.sqrt(np.add.reduceat(x*x,i[:-1])/(i[1:]-i[:-1]))
    a=.49*peak+.51*energy
    soft=np.convolve(a,[.19,.62,.19],'same')[:n]
    levels=np.maximum(.00001,.28*soft+.72*a)
    scale=np.clip(((levels/.298)**.69),.026,1.30)
    return scale

def order_values(order,x):
    n=len(x)
    a=amplitudes(order,max(48,n))
    return np.interp(x,np.linspace(0,1,len(a)),a)

@lru_cache(maxsize=128)
def trace(order,n,h,bw,gap=0):
    """Reusable uncolored waveform at local x=[0,1] times n, in real time order."""
    amp=amplitudes(order,n)
    path=sk.Path()
    for i,peak in enumerate(amp):
        r=max(bw*.47,float(peak*h))
        path.addRoundRect(rect(i+.5-bw*.5,-r,bw,2*r),bw*.5,bw*.5)
    return path

@lru_cache(maxsize=128)
def bars(order,w,h,pitch=5,ratio=.51):
    n=max(2,round(w/pitch))
    step=w/n
    thickness=step*ratio
    amp=amplitudes(order,n)
    path=sk.Path()
    for i,peak in enumerate(amp):
        r=max(thickness*.48,float(peak*h))
        path.addRoundRect(center((i+.5)*step,0,thickness,2*r),thickness*.5,thickness*.5)
    return path

def wave(c,order,x,y,w,h,col=VIOLET,pitch=5,ratio=.51,alpha=1):
    if alpha<=.001 or w<1 or h<.01:return
    q=round(w)
    with posed(c,x,y,w/q,1):draw(c,bars(order,q,round(h,1),pitch,ratio),col,alpha)

@lru_cache(maxsize=24)
def segments(text,size,weight,track,pitch):
    ink=run(text,size,weight,track)
    l,t,r,b=ink.ink
    w,h=ceil(r-l)+8,ceil(b-t)+8
    s,c=layer(w,h)
    c.translate(w*.5,h*.5)
    draw(c,ink.path,WHITE)
    alpha=pixels(s.makeImageSnapshot())[:,:,3]
    xs=np.arange(pitch*.5,w,pitch)
    rows=[]
    for j,x0 in enumerate(xs):
        i=max(0,min(w-1,round(x0)))
        v=alpha[:,i]>96
        edge=np.flatnonzero(np.diff(np.r_[False,v,False].astype(np.int8)))
        if not len(edge):
            rows.append((j,x0-w*.5,-1,1,0.,0.,0))
            continue
        limits=edge.reshape(-1,2).astype('f')-h*.5
        weights=np.diff(limits,axis=1).ravel()
        acc=np.r_[0,np.cumsum(weights)/weights.sum()]*2-1
        for k,(a,b) in enumerate(limits):
            rows.append((j,x0-w*.5,acc[k],acc[k+1],a,b,1))
    v=np.asarray(rows,dtype='f')
    return v,len(xs),w

def phase(f):
    v=np.clip(f,0,1)
    return v*v*(3.-2.*v)

def transcribe(c,f,start,stop,*,text,size,x=CX,y=CY,weight=460,track=-.018,
               order=cut.FULL,initial_width=1500,initial_y=CY,initial_amp=90,
               pitch=6,source=VIOLET,detail=CORAL,final=PLUM,stagger=.46,
               reverse=False,origin='left',thickness=.57,alpha=1):
    if alpha<.002:return
    t=u(f,start,stop)
    if reverse:t=1-t
    if t>=.9999:
        write(c,text,x,y,size,final,weight,track,a=alpha)
        return
    v,n,w=segments(text,size,weight,track,pitch)
    idx=v[:,0].astype('i')
    target=v[:,1]
    q=(idx+.5)/n
    amplitude=amplitudes(order,n)[idx]*initial_amp
    amplitude=np.maximum(amplitude,initial_width/n*thickness*.48)
    if origin=='out':timing=np.abs(q-.5)*2
    elif origin=='in':timing=1-np.abs(q-.5)*2
    elif origin=='right':timing=1-q
    else:timing=q
    delay=timing*stagger
    # Long-range translation leads the vertical split by several frames.
    local=(t-delay)/(1-stagger)
    p=phase(local)
    rise=phase((t-.53*delay)/(1-.53*stagger))
    alignment=phase((local-.31)/.50)
    z=np.maximum(phase((t-.23*delay)/(1-.23*stagger)),alignment)
    rise=np.maximum(rise,alignment)
    c0=(q-.5)*initial_width
    from_top=amplitude*v[:,2]
    from_bottom=amplitude*v[:,3]
    xx=x+c0+(target-c0)*z
    cy=initial_y+(y-initial_y)*rise
    bright=np.sin(p*pi)
    # A small travelling overshoot driven by the original sound magnitude.
    jolt=bright*(amplitude*.095+3.)*np.cos(q*2*pi)
    top=cy+from_top+(v[:,4]-from_top)*p-jolt
    bottom=cy+from_bottom+(v[:,5]-from_bottom)*p+jolt
    old_w=initial_width/n*thickness
    wide=old_w+(pitch+.45-old_w)*z
    wide*=1-(1-v[:,6])*p**.7
    # Release each completed region to the true vector glyph. Early letters
    # no longer wait for the other end of the phrase to become clean.
    release=phase((local-.815)/.182)
    colors=np.minimum(32,np.maximum(0,(p*32+.5).astype('i')))
    paths={}
    untouched=set()
    for row,(X,T,B,Q,k) in enumerate(zip(xx.tolist(),top.tolist(),bottom.tolist(),wide.tolist(),colors.tolist())):
        if Q<.02 or B-T<.05:continue
        if k==0:
            j=idx[row]
            if j in untouched:continue
            untouched.add(j)
            T=cy[row]-amplitude[row]
            B=cy[row]+amplitude[row]
        if k not in paths:paths[k]=sk.Path()
        radius=min(.5*Q,.5*(B-T))*(1-(k/32)**2)
        paths[k].addRoundRect(rect(X-Q*.5,T,Q,B-T),radius,radius)
    active=np.max(release)>.001
    if active:
        # Destination-out followed by plus is an exact premultiplied mix.
        # Both masks use the same gradient in display space.
        v0=run(text,size,weight,track)
        L=floor(min(float((xx-wide*.5).min()),x+v0.ink[0]))-5
        T=floor(min(float(top.min()),y+v0.ink[1]))-5
        R=ceil(max(float((xx+wide*.5).max()),x+v0.ink[2]))+5
        B=ceil(max(float(bottom.max()),y+v0.ink[3]))+5
        s,d=layer(R-L,B-T)
        d.translate(-L,-T)
    else:d=c
    for k,path in paths.items():
        p0=k/32
        if p0<.42:col=blend(source,detail,p0/.42)
        else:col=blend(detail,final,(p0-.42)/.58)
        draw(d,path,col,1 if active else alpha)
    if active:
        at=np.linspace(0,1,71)
        fades=np.interp(at,q,release)
        mask=[tint(WHITE,float(r)) for r in fades]
        ink=[tint(final,float(r)) for r in fades]
        pos=at.tolist()
        with posed(d,x,y):
            box(d,rect(L-x,T-y,R-L,B-T),WHITE,mode=OUT,
                shader=linear(-w*.5,0,w*.5,0,mask,pos))
            draw(d,v0.path,WHITE,mode=PLUS,shader=linear(-w*.5,0,w*.5,0,ink,pos))
        image(c,s.makeImageSnapshot(),rect(L,T,R-L,B-T),alpha)

def pulse_still():
    s,c=layer(1280,720,CANVAS)
    c.scale(2/3,2/3)
    for y,p in zip([150,401,667,930],[.0,.38,.72,1.]):
        transcribe(c,p,0,1,text='Your voice becomes text.',size=128,x=CX,y=y,initial_width=1420,initial_amp=74,initial_y=y,pitch=5,source=PLUM,detail=CORAL)
    jpg(PROOF/'type-transfer.jpg',s.makeImageSnapshot(),98)
if __name__=='__main__':pulse_still()
