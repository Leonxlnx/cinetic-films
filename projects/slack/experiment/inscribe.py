"""The earlier freehand mark returns here as an editorial stroke only.

One coral fold leaves the first passing impression. Its point lays down
the same amber mark as the choice on the shared image. The agreement starts
to turn blue with the second impression. At release the free end flows
over the next word. Its blue tip falls onto the i of print.
"""
from echo import *
from echo import change_ink, curves, handoff as previous
from notespage import CHECK

ARRIVAL = 2133.
TRACK_X = track(ARRIVAL,0)[0] - 33.
INK = blend(0xF99F14,AMBER,.61)
JOIN = 2295.
LEFT_EDGE = TASK_LINE.parts('Send the','blue cover','to print by noon.')
CHOICE = LEFT_EDGE[1]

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

def brush(c,t):
    data=pressure(t)
    if data is not None:
        loc,norms,radius,seq=data
        vec=norms*radius[:,None]
        tint=INK
        if t<2141.:tint=blend(0xFF8557,INK,ease(t,2135.,2142.))
        if t>2290.:tint=blend(INK,TONE,ease(t,2289.5,2294.8))
        shape=path(np.vstack((loc+vec,(loc-vec)[::-1])).tolist(),True)
        mark(c,shape,tint)
        for k in (0,-1):disc(c,*loc[k],float(radius[k]),tint)
    if 2292.<t<2305.:
        dx,dy=DOT
        hit=swing(t,2292.,2296.3,.55,2.,1.61)*ease(t,2305.,2296.3)
        rise=max(0.,hit*11.-2.8)
        col=blend(TONE,UI,ease(t,2296.,2305.)*.18)
        disc(c,dx,dy-rise,4.76+10.54*hit,col,ease(t,2292.,2294.5)*ease(t,2305.,2302.))

def edit(c,t):
    if t<ARRIVAL or t>=2305.:return approved(c,t)
    if t<2292.:
        impression(c,t,2)
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            article(c,t,3)
        sentence(c,t)
    else:
        approved(c,t)
    with paper(c,t):
        change_ink(c,t)
        brush(c,t)

def compare(c,t,option):
    if option==0:return approved(c,t)
    if option==3:return edit(c,t)
    return previous(c,t,option)
