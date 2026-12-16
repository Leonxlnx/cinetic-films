"""Two private studies on the passage from decision to printing.

No cursor, control, document change or activity indicator is added.
This layer lives in the editorial split after the notes screen has gone.
All geometry follows the moving type on the paper. Offsets are measured in
the held 1920 raster and lifted onto the exact baseline of the action.
"""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
BASE=EX.parent
sys.path[:0]=[str(BASE),str(BASE.parent)]
import guard
guard.gentle()
guard.budget(BASE,10)

from studio import *
from signature import finish as approved
from handoff import TASK_LINE, written_pose, track, roll, impression, group, article, row
from whatprint import FRAGMENTS, keyword, ACTION_PRINT, casting, TONE
from sharedview import AMBER
from voice import ORANGE, AZURE, foil, inkspur

X0, Y0, Z0 = written_pose(2117.)
LEFT = X0 + FRAGMENTS[2].l * Z0
RIGHT = X0 + FRAGMENTS[3].r * Z0
STEM = TASK_LINE.span(FRAGMENTS[5].marks[2].start,FRAGMENTS[5].marks[2].end)
DOT = (X0+STEM.cx*Z0, Y0+(STEM.t+.5*STEM.w)*Z0)
BLUE_INK = 0x005AAF
WARM_INK = 0xF5A814
BEGIN = 2130.
END = 2307.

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

def handoff(c,t,design):
    if t<BEGIN or t>=END:return approved(c,t)
    if t<2292.:
        impression(c,t,2)
        with save(c):
            crop(c,0.,-210.,W,max(0.,roll(t)+210.),0,False)
            group(c,t)
            article(c,t,3)
        if design==2:
            with paper(c,t):ribbons(c,t)
        row(c,t)
    else:
        approved(c,t)
        if design==2:
            with paper(c,t):ribbons(c,t)
    with paper(c,t):
        change_ink(c,t)
        if design==1:gesture(c,t)

# Draw with a rounded pressure tip. This is the freehand rhythm of the mark
# in the earlier shared-screen view, newly fitted to a typographic aperture.
# It takes a long rightward top stroke, a short return that crosses it and a
# lifting tail. The lower edge is wider where the hand would slow down.
INCOMING = np.array([
    [638.,622.], [679.,647.],[613.,793.],[786.,773.]
])
AROUND = np.array([
    [786.,773.], [871.,763.],[1013.,749.],[1048.,777.],
    [1067.,792.],[1069.8,812.],[1069.6,839.],
    [1069.4,877.],[1046.,890.],[984.,896.],
    [865.,907.],[725.,895.],[695.,875.],
    [673.,860.],[680.,808.],[693.,790.],
    [706.,772.],[751.,768.],[791.,767.],
    [835.,765.9],[867.,770.],[905.,778.]
])
OUTGOING = np.array([
    [905.,778.], [981.,794.],[1038.,709.],[1140.,717.],
    [1205.,722.],[1257.,747.],list(DOT)
])
def curves(points):
    t=np.linspace(0.,1.,81)[:-1,None]
    out=[]
    for j in range((len(points)-1)//3):
        a,b,c,d=points[3*j:3*j+4]
        out.append(a*(1.-t)**3 + 3.*b*(1.-t)**2*t + 3.*c*(1.-t)*t**2 + d*t**3)
    return np.concatenate(out,axis=0)

@lru_cache(maxsize=1)
def thread():
    a,b,c=map(curves,(INCOMING,AROUND,OUTGOING))
    pts=np.vstack((a,b,c,OUTGOING[-1:]))
    dx=np.linalg.norm(np.diff(pts,axis=0),axis=1)
    d=np.r_[0.,np.cumsum(dx)]
    tangent=np.gradient(pts,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    normal=tangent[:,::-1]*[1.,-1.]
    return pts,normal,d,d[len(a)],d[len(a)+len(b)]

def line_lengths(t):
    pts,n,d,first,last=thread()
    take=swing(t,2131.,2143.,.456,1.38,1.44)
    cast=swing(t,2141.1,2184.8,.51,1.193,1.23)
    cast+=.012*sin(tau*2.*cast)*sin(pi*cast)
    lift=swing(t,2266.,2294.4,.51,1.48,1.57)
    q=first*take+(last-first)*cast+(d[-1]-last)*lift
    cut=swing(t,2139.,2152.,.52,1.43,1.56)
    leave=swing(t,2252.,2299.,.46,1.46,1.76)
    s=first*cut+(d[-1]-first)*leave
    return s,q

def stroke(c,start,end,t):
    pts,n,d,first,last=thread()
    if end<=start+.005:return
    i,j=np.searchsorted(d,[start,end])
    seq=np.r_[start,d[i:j],end]
    def gather(source):
        return np.column_stack((np.interp(seq,d,source[:,0]),np.interp(seq,d,source[:,1])))
    loc=gather(pts)
    norms=gather(n)
    # A subtle change in drag follows the same speed profile as the mark.
    lead=ease(t,2131.,2134.)*ease(t,2299.,2296.7)
    a=1.+.037*np.cos(seq*.023)+.064*np.cos(seq*.009-.57)
    b=.57+.43*np.minimum(1.,np.maximum(.0,seq-start)/67.)**.68
    b+=.132*np.exp(-((seq-end+13.)/40.)**2)
    radius=(6.3*a*b)*lead
    vec=norms*radius[:,None]
    # The face has a warm denser edge where the gold touches white paper.
    tint=blend(0xF99F14,AMBER,.61)
    if t<2141.:tint=blend(0xFF8452,tint,ease(t,2132.,2141.))
    if t>2290.:tint=blend(tint,TONE,ease(t,2290.,2296.))
    p=path(np.vstack((loc+vec,(loc-vec)[::-1])).tolist(),True)
    mark(c,p,tint)
    for k in (0,-1):disc(c,*loc[k],float(radius[k]),tint)

def gesture(c,t):
    a,b=line_lengths(t)
    stroke(c,a,b,t)
    if 2290.<t<2305.:
        # The end of the pressure stroke turns into the actual dot of i.
        dx,dy=DOT
        hit=swing(t,2290.,2295.,.53,2.,2.)*ease(t,2305.,2295.)
        rise=max(0.,hit*8.9-2.8)
        col=blend(TONE,UI,ease(t,2296.,2305.)*.18)
        disc(c,dx,dy-rise,4.76+8.37*hit,col,ease(t,2290.,2294.)*ease(t,2305.,2302.))

# Alternate route. A fragment of each passing voice settles on the upper
# and lower edges of the note. The strips subsequently register at the
# destination and pull apart as one curved line ready for the press.
def ribbons(c,t):
    for id in (0,1):
        for j in range(31):
            q=j/30.
            side=1.-q if id else q
            duty=sin(pi*(.039+.922*q))
            sx=mix(LEFT,RIGHT,q)
            seed=(2177.15 if id else 2131.63)+4.78*side
            if t<=seed:continue
            travel=swing(t,seed,seed+20.+7.*side,.46,1.7,2.8)
            advance=swing(t,2240.+side*14.,2290.1+side*7.,.58,2.02,2.42)
            strength=ease(t,seed,seed+3.1)*(1.-ease(t,2292.+side*7.,2298.+side*7.))
            if strength<=.001:continue
            sign=1. if id else -1.
            peak=.68*bump((q-.26)/.147)+.54*bump((q-.638)/.146)+.36*bump((q-.868)/.073)
            height=(6.+peak*43.*(.77+.21*cos(t*.173-j*1.83)))
            h=height*(.84+.21*sin(j*.46+t*.32))*duty
            aim=785.-h if id else 883.+h
            start=622.
            px,py=cubic((sx,start),(sx+sign*64.,start+84.),(sx-sign*46.,aim-sign*96.),(sx,aim),travel)
            h=max(3.,mix(22.,h,travel))
            dest=1188.+q*147.
            baseline=784.-h*.44 if id else 898.+h*.44
            px,py=cubic((px,py),(px+49.,py-sign*65.),(dest-81.,baseline-sign*77.),(dest,baseline),advance)
            h*=1.-.56*advance
            ink=stops(.52+.28*sin(.51*j+t*.19)+.15*cos(.57*j+t*.294),AZURE if id else ORANGE)
            ink=blend(ink,TONE if id else WARM_INK,.24+.53*advance)
            w=(7.99+2.42*advance)*strength
            angle=(28.*sin(travel*pi)+47.*sin(advance*pi))*sign
            with save(c,px,py,1.,angle):
                inkspur(c,0.,0.,h*strength,w,ink,fine=.3,under=TONE)
