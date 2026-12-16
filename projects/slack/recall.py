"""From the spoken choice to the printed outcome.

An editorial mark is released only in the split after the notes screen.
It echoes the amber loop from the live choice. The same stroke gathers
blue ink from the decision, unrolls and transfers it to the i in print.
There is no new cursor or UI state. The original task remains open.
"""
from studio import *
from handoff import TASK_LINE, written_pose, track, roll, impression, group, article, row, caption
from whatprint import FRAGMENTS, keyword, ACTION_PRINT, casting, TONE, roll_away, print_line
from sharedview import AMBER
from notespage import CHECK
from duet import FELT

FIRST=2133
LAST=2314
X0, Y0, Z0 = written_pose(2117.)
LEFT = X0 + FRAGMENTS[2].l * Z0
RIGHT = X0 + FRAGMENTS[3].r * Z0
STEM = TASK_LINE.span(FRAGMENTS[5].marks[2].start,FRAGMENTS[5].marks[2].end)
DOT = (X0+STEM.cx*Z0, Y0+(STEM.t+.5*STEM.w)*Z0)
BLUE_INK = 0x005AAF

def paper(c,t):
    """Match the live position, scale and baseline of the original line."""
    x,y,z = written_pose(t)
    return save(c,x,y,z/Z0,origin=(X0,Y0))

def change_ink(c,t):
    # The paper keeps the checkbox open. A passing voice stains only the
    # choice and leaves the rest of the sentence at its original contrast.
    if t<2180. or t>=2299.:return
    amount=ease(t,2180.,2209.)
    front=mix(RIGHT+48.,LEFT-58.,amount)
    retire=mix(LEFT-48.,RIGHT+58.,swing(t,2265.,2299.,.48,1.6,2.1))
    with save(c,X0,Y0,Z0):
        for frag in FRAGMENTS[2:4]:
            for ch in frag.marks:
                g=TASK_LINE.span(ch.start,ch.end)
                sx=X0+g.cx*Z0
                arrival=ease(sx,front-32.,front+34.)
                release=ease(sx,retire-34.,retire+32.)
                level=arrival*release
                if level<.003:continue
                wet=bump((sx-front)/54.)
                col=blend(BLUE_INK,0x066CC8,.79*wet)
                mark(c,g.path,col,a=level)

def curves(points):
    t=np.linspace(0.,1.,81)[:-1,None]
    out=[]
    for j in range((len(points)-1)//3):
        a,b,c,d=points[3*j:3*j+4]
        out.append(a*(1.-t)**3 + 3.*b*(1.-t)**2*t + 3.*c*(1.-t)*t**2 + d*t**3)
    return np.concatenate(out,axis=0)

ARRIVAL = float(FIRST)
TRACK_X = track(ARRIVAL,0)[0] - 33.
MARK_INK = blend(0xF99F14,AMBER,.61)
JOIN = 2295.
LEFT_EDGE = TASK_LINE.parts('Send the','blue cover','to print by noon.')

def space(t):
    # The outer pieces borrow just over five phone pixels from the margins.
    # Return those pixels before the approved take lifts the word print.
    return 32.*swing(t,2134.,2151.,.51,1.63,2.1)*swing(t,2292.,2266.,.41,2.,2.7)

def sentence(c,t):
    x,y,z=written_pose(t)
    gap=space(t)
    if gap<.0002:return row(c,t)
    with save(c,x,y,z):
        for j,g in enumerate(LEFT_EDGE):
            with save(c,(j-1)*gap/Z0,0.):
                if not j:box(c,TASK_LINE.l-19.41,TASK_LINE.cy-6.15,11.84,11.84,CHECK,2.55,s=.89)
                mark(c,g.path,UI)

# The descending stem, orbit and release share exact tangents.
ENTRY = np.array([
    [TRACK_X,622.], [TRACK_X+3.,687.],[623.,804.],[756.,774.]
])
CIRCLE = np.array([
    [756.,774.], [862.4,750.],[1026.,743.],[1074.,789.],
    [1122.,835.],[1076.,886.],[1025.,897.],
    [948.5,913.5],[809.,912.],[728.,890.],
    [669.68,874.16],[642.4,845.6],[676.,799.],
    [706.24,757.06],[814.,754.],[864.,771.]
])
OPEN = np.array([
    [864.,771.], [953.,801.26],[1013.,699.],[1134.,706.],
    [1218.7,710.9],[1250.,754.],list(DOT)
])

@lru_cache(maxsize=1)
def line_data():
    a,b,c=map(curves,(ENTRY,CIRCLE,OPEN))
    pts=np.vstack((a,b,c,OPEN[-1:]))
    dx=np.linalg.norm(np.diff(pts,axis=0),axis=1)
    d=np.r_[0.,np.cumsum(dx)]
    tangent=np.gradient(pts,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normal=tangent[:,::-1]*[1.,-1.]
    return pts,normal,d,d[len(a)],d[len(a)+len(b)]

def distances(t):
    pts,n,d,first,last=line_data()
    take=swing(t,ARRIVAL,2144.,.42,1.63,1.36)
    cast=swing(t,2142.,2183.4,.51,1.206,1.322)
    cast+=.012*sin(tau*2.*cast)*sin(pi*cast)
    lift=swing(t,2267.,JOIN,.498,1.89,1.39)
    q=first*take+(last-first)*cast+(d[-1]-last)*lift
    cut=swing(t,2135.1,2148.5,.51,1.5,1.42)
    leave=swing(t,2254.,2298.,.56,1.44,1.39)
    s=first*cut+(d[-1]-first)*leave
    return s,q

def pressure(t):
    start,end=distances(t)
    if end<=start+.005:return
    pts,n,d,first,last=line_data()
    i,j=np.searchsorted(d,[start,end])
    seq=np.r_[start,d[i:j],end]
    def gather(source):
        return np.column_stack((np.interp(seq,d,source[:,0]),np.interp(seq,d,source[:,1])))
    loc=gather(pts)
    norms=gather(n)
    wet=ease(t,ARRIVAL,2135.8)
    a=1.+.068*np.cos(seq*.023)+.082*np.cos(seq*.009-.57)
    b=.57+.43*np.minimum(1.,np.maximum(.0,seq-start)/67.)**.68
    b+=.132*np.exp(-((seq-end+13.)/40.)**2)
    pluck=ease(t,2144.,2138.)
    thrust=ease(t,2266.,2282.)*ease(t,2296.,2293.)
    # The initial fold leaves as a rounded pressure ridge.
    radius=(7.09*a*b)*wet
    radius*=1.+(.73*pluck+.44*thrust)*np.exp(-((seq-end+9.)/45.)**2)
    return loc,norms,radius,seq

def subpath(c,loc,norms,radius,color):
    if not len(radius):return
    if len(radius)>1:
        vec=norms*radius[:,None]
        shape=path(np.vstack((loc+vec,(loc-vec)[::-1])).tolist(),True)
        mark(c,shape,color)
    for k in (0,-1):disc(c,*loc[k],float(radius[k]),color)

def split(c,data,amount,tip,root):
    loc,norms,radius,seq=data
    if amount<=.001:return subpath(c,loc,norms,radius,tip)
    if amount>=.999:return subpath(c,loc,norms,radius,root)
    # Both colors meet at a single advancing point on the submitted line.
    f=mix(seq[0],seq[-1],amount)
    j=int(np.clip(np.searchsorted(seq,f),1,len(seq)-1))
    q=u(f,seq[j-1],seq[j])
    p=mix(loc[j-1],loc[j],q)
    n=mix(norms[j-1],norms[j],q)
    r=mix(radius[j-1],radius[j],q)
    subpath(c,np.vstack((p,loc[j:])),np.vstack((n,norms[j:])),np.r_[r,radius[j:]],tip)
    subpath(c,np.vstack((loc[:j],p)),np.vstack((norms[:j],n)),np.r_[radius[:j],r+.4],root)

def brush(c,t):
    ink=pressure(t)
    if ink is not None:
        if t<=2268.:
            tint=blend(0xFF8557,MARK_INK,ease(t,2135.,2142.)) if t<2141. else MARK_INK
            subpath(c,*ink[:3],tint)
        else:
            split(c,ink,swing(t,2270.,2292.6,.41,1.73,1.92),MARK_INK,TONE)
    if 2293.3<t<2295.:
        disc(c,*DOT,5.17,TONE,ease(t,2293.3,2294.3))
    if 2294.1<t<2303.:
        dx,dy=DOT
        hit=swing(t,2294.1,2296.9,.51,1.52,1.81)*ease(t,2303.,2296.9)
        rise=max(0.,hit*10.54-1.6)
        disc(c,dx,dy-rise,4.76+10.54*hit,TONE,ease(t,2294.1,2295.)*ease(t,2303.,2302.))

def receive(c,t):
    # Retain the original closing movement. Only the ink inside print
    # follows the new point of contact through its first few frames.
    if t<2305.:
        impression(c,t,2)
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            caption(c,t)
    else:
        box(c,0.,0.,W,H,WHITE)
        if roll(t)>0.:box(c,0.,0.,W,roll(t),FELT)
    px,py,wi=keyword(t)
    x,y,z=written_pose(t)
    roll_away(c,t,x,y,z)
    if t<2305.:
        # Keep the original text at full contrast while the dye moves out
        # of its metered point. At this scale print is still the exact Lato.
        cx=x+(DOT[0]-X0)*z/Z0
        cy=y+(DOT[1]-Y0)*z/Z0
        r=mix(4.9,147.,swing(t,2294.6,2305.,.53,1.42,1.44))
        base=blend(UI,TONE,ease(t,2295.,2314.))
        ramp=grad_rad(cx,cy,r,[TONE,TONE,base],[0.,.78,1.])
        # Counterspace draws the unaltered Lato while the width begins
        # changing. The pressure field is circular in camera coordinates.
        with save(c):
            q=sk.Path()
            q.addPath(ACTION_PRINT.path)
            mat=sk.Matrix.Scale(wi/ACTION_PRINT.w,wi/ACTION_PRINT.w)
            mat.postTranslate(px-ACTION_PRINT.cx*wi/ACTION_PRINT.w,
                              py-ACTION_PRINT.cy*wi/ACTION_PRINT.w)
            q.transform(mat)
            mark(c,q,ramp)
    else:
        casting().draw(c,px,py,wi,TONE,ease(t,2305.,2330.))

def draw(c,t):
    if t<2292.:
        impression(c,t,2)
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            article(c,t,3)
        sentence(c,t)
    elif t<2294.6:
        print_line(c,t)
    else:
        receive(c,t)
    with paper(c,t):
        change_ink(c,t)
        brush(c,t)
