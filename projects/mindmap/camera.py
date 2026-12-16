"""Absolute-time native exposures for the mobile and local masters."""
from film import *

# Each cut occurs at an integer millisecond. Boundaries are a storage choice,
# never a reset of camera time or a second exposure of a still frame.
def snap(b):return int(3*round(frame(b)/3.))
PIECES=(0,*[snap(b) for b in (9.5,21.99,33.78,43.5,46.65,54.2)],END_FRAME)
AVC=dict(width=1920,height=1080,crf=15.45,preset='fast',profile='high',level='4.2',fps=60)
# start beat, time samples, exposure in frames
TIMING=(
(-1.,9,.427),(.78,8,.382),(2.14,9,.483),(3.214,15,.569),
(3.92,8,.443),(6.75,7,.407),(7.922,4,.392),
(9.633,11,.456),(11.388,4,.36),(12.888,8,.387),
(15.73,5,.361),(16.702,11,.429),(19.311,5,.381),
(20.699,9,.428),(21.885,7,.379),(22.535,8,.397),
(24.824,5,.361),(25.567,8,.384),(27.304,12,.43),
(29.822,9,.425),(30.813,6,.378),(32.648,9,.417),
(33.769,7,.383),(34.902,4,.381),(36.973,8,.413),
(38.214,4,.377),(38.689,8,.411),(39.793,4,.377),(41.418,9,.413),(43.32,6,.373),
(44.013,13,.391),(45.328,9,.419),(46.506,7,.413),
(47.131,11,.453),(48.542,8,.403),(51.076,9,.406),
(53.69,5,.381),(54.336,11,.432),(55.667,8,.438),
(56.113,10,.422),(56.39,15,.422),(56.786,9,.42),
(57.28,13,.422),(58.225,10,.422),(58.689,7,.388),(59.901,5,.377),
(63.243,4,.377))
def proof_exposure(f):
    b=beat(f)
    for start,n,width in reversed(TIMING):
        if b>=start:return n,width
    return TIMING[0][1:]
# The projection study in tests/sampling_plan.py measures moving edges
# in screen pixels. Densify only the native exposures with fast travel.
# These ranges do not alter shutter width, cue timing or animation curves.
DENSE=(
    (107, 117, 16),
    (117, 141, 32),
    (141, 145, 20),
    (145, 169, 24),
    (421, 429, 20),
    (429, 445, 32),
    (445, 455, 20),
    (455, 477, 32),
    (477, 480, 20),
    (562, 592, 20),
    (615, 650, 16),
    (717, 722, 28),
    (722, 733, 60),
    (733, 760, 20),
    (760, 783, 26),
    (783, 787, 20),
    (787, 798, 44),
    (798, 812, 28),
    (940, 954, 36),
    (965, 979, 20),
    (1006, 1024, 12),
    (1105, 1116, 12),
    (1167, 1174, 28),
    (1174, 1188, 54),
    (1204, 1237, 20),
    (1282, 1289, 20),
    (1399, 1423, 20),
    (1644, 1687, 16),
    (1767, 1816, 17),
    (1871, 1916, 26),
    (1916, 1960, 16),
    (1980, 2004, 24),
    (2004, 2027, 28),
    (2027, 2059, 24),
    (2092, 2124, 16),
    (2210, 2240, 16),
    (2318, 2329, 14),
    (2390, 2411, 22),
)
def exposure(f):
    n,w=proof_exposure(f)
    # A wider shutter follows the magnifier for a fraction of a beat.
    # This smooths peripheral shimmer as tiny neighboring colors resolve.
    w=mix(w,.982,soft(f,138.,148.)*soft(f,175.,160.))
    for start,stop,taps in DENSE:
        if start<=f<stop:return max(n,taps),w
    return n,w
@lru_cache(maxsize=32)
def native_lattice(n):
    """Rank the jitter pairs by their projection on the three axes.

    Pairing a linear time sweep with a linear diagonal pixel sample can
    sharpen one moving edge and blur the opposite one. Keep time exact
    and choose a low-discrepancy permutation with no directional bias.
    """
    strata=((np.arange(n)+.5)/n-.5)
    opts=[]
    for h in range(1,n):
        if math.gcd(h,n)>1:continue
        for k in range(1,n):
            if math.gcd(k,n)>1:continue
            for ax,ay in ((n//3,n//4),(0,n//2),(2*n//3,n//5),(n//2,2*n//3),(n//4,n//2)):
                p=np.arange(n)
                plan=np.column_stack((strata,strata[(p*h+ax)%n],strata[(p*k+ay)%n]))
                g=plan.T@plan/n
                cost=np.sum(np.abs(g-np.diag(g.diagonal())))
                delta=plan[:,None,:]-plan[None,:,:]
                delta-=np.round(delta)
                dist=np.sum(delta**2,axis=2)+np.eye(n)
                cost-=.051*np.min(dist)
                opts.append((float(cost),plan))
    return tuple(map(tuple,min(opts,key=lambda x:x[0])[1].tolist()))
@lru_cache(maxsize=32)
def production_lattice(n):
    """Exposure in the middle of each time stratum.

    Pair each point of the R2 sequence with its opposite at the adjacent
    time. This cancels spatial drift over a whole exposure and near the
    moving edge of a cell. For short holds, use a small ranked pixel grid.
    """
    if n<8:return native_lattice(n)
    positions=[]
    for i in range(n//2):
        x=((i+.5)*.7548776662)%1.-.5
        y=((i+.5)*.5698402910)%1.-.5
        positions.extend([(x,y),(-x,-y)])
    if len(positions)<n:positions.insert(n//2,(0.,0.))
    return tuple(((i+.5)/n-.5,x,y) for i,(x,y) in enumerate(positions))
class Native(Film):
    def __init__(self,width=1920,precision=None):
        super().__init__(width,precision or ('f4' if width>=1920 else 'f2'))
    def frame(self,f,multiplier=1.):
        n,w=(exposure if self.w>=1920 else proof_exposure)(f)
        count=max(3,round(n*multiplier))
        self.begin()
        plan=production_lattice if self.w>=1920 else native_lattice
        for u,x,y in plan(count):
            self.sample(beat(f+u*w),(x,y),1./count)
        return self.finish(f)
if __name__=='__main__':
    total=0
    for i,(l,r) in enumerate(zip(PIECES,PIECES[1:]),1):
        n=sum(exposure(f)[0] for f in range(l,r))
        print(i,l,r-1,r-l,n,round(n/(r-l),2));total+=n
    print('Total',total)

