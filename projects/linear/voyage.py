"""The map takes on relief. No device or product screen is captured."""
from blocking import *
import harbor as H
import bay
MAP_ENTRY=1536
FIRST_RAIL=1576
FIRST_CITY=1588
LAST_PLAN=1665
BRAKE=1936
RELEASE=2030
BOARD=2060
POSTER=2106

def distance(f):
    return glide(f,[(1440,-462.,1.),(1536,-356.,1.21),(1606,-269.,1.22),(1715,-145.,1.09),
            (1783,-78.,.87),(1842,-33.,.65),(1904,-3.69,.211),(BRAKE,0),
            (RELEASE,0),(2060,4.7,.32),(2130,43.,.78)])
def angle(f):
    return glide(f,[(1580,0),(1636,-8.7,-.242),(1730,-24.4),(1802,-18.5,.165),
                    (1911,4.08,.184),(1994,12.,.022),(2054,12.72),(2122,11.88)])
def shot(f):
    # Start on precisely the flat chart. Descend as the paper spreads on either side of the rails.
    span=glide(f,[(1536,640),(1602,612,-1.15),(1664,490,-1.91),(1740,360,-1.52),
                   (1822,265,-.771),(1929,206,-.281),(1994,198,-.026),(2090,196.27,-.015)])
    el=glide(f,[(1592,90),(1650,65.6,-.49),(1707,48,-.17),(1812,37.5,-.076),
                 (1934,26.35,-.061),(1994,24,-.014),(2090,23.3)])
    # The change of scale is driven by projection and the arriving carriage.
    x=glide(f,[(1536,0),(1602,-50.5,-1.45),(1676,-118.5),(1731,-106,.53),(1810,-48.3,.76),
              (1916,-5.7,.167),(1994,0,.006),(2090,.41)])
    y=glide(f,[(1536,0),(1617,-11,-.23),(1684,-19),(1738,-9,.45),
              (1810,17.2,.27),(1906,32.2,.062),(1994,35,.006),(2090,35.35)])
    z=glide(f,[(1544,0),(1632,5.51,.116),(1722,12.3,.03),(1919,14.68,.005),(1994,15),(2090,15)])
    sy=glide(f,[(1540,540),(1657,481,-.06),(1753,505,.44),(1868,543,.18),(1994,554,.02),(2090,555)])
    return H.solve_view((x,y,z),(960,sy),span,el,angle(f))

def parameters(f):
    return ((f-1683)/60,shot(f),distance(f),
            glide(f,[(1564,0),(1621,.40,.0087),(1726,1.05)]),
            glide(f,[(1594,0),(1730,22,.20),(1956,49,.028),(2090,52)]),
            glide(f,[(1582,0),(1750,.75),(1971,.71)]))
def rising_track(f):
    u=parameters(f)[3];r=sm(u,.03,.89)
    return lerp(1.81,H.TRACK_Z,r)
@cache
def transit_path():
    return [(d,H.where(d)[:2]) for d in range(-537,553,5)]
def turning_page(f,m,width=0):
    """A pair of outward-moving contours tied to the route geometry.
    The foreground opens a fraction before the background."""
    d0=distance(f);z=rising_track(f)
    upper=[];lower=[]
    lead=glide(f,[(1575,-271,2.1),(1591,-195,8.4),(1608,26,15.),(1649,584,11),(1665,670)])
    back=glide(f,[(1575,-286,-2.3),(1608,-555,-4),(1665,-575)])
    p=sat((f-1575)/12)
    total=1887.;nominal=p*(1920/shot(f).span)*6.28+width
    for d,(u,v) in transit_path():
        if d<back-5 or d>lead+5:continue
        x,y=projected_point(m,u,v,z)
        feather=sm(d,back-6,back+14)*sm(d,lead+7,lead-18)
        broad=sm(d,back-6,back+94)*sm(d,lead+5,lead-187)
        lag=sm(d,-428,410)*24
        gap=sm(f,1587+lag,1638+lag)
        wide=sm(f,1592+lag,1641+lag)
        cap=feather*nominal
        r0=cap+total*wide*broad
        r1=cap+total*gap*broad
        upper.append((x,y-r0));lower.append((x,y+r1))
    if not upper:return sk.Path()
    return poly(upper+lower[::-1],True)
def prior_chart(c,f):
    view=shot(f)
    with save(c):
        projected_plane(c,H.projections(view),0)
        bay.mapview(c,(f-1384)/60,1,distance(f),0,0,ui=0)
def crossing(c,f,m):
    frame=parameters(f)
    t,view,d,unfold,aperture,mood=frame
    Pm=H.projections(view)
    gap=turning_page(f,Pm)
    lip=turning_page(f,Pm,1.26)
    with save(c):
        c.clipPath(lip,sk.ClipOp.kDifference,True)
        projected_plane(c,Pm,rising_track(f))
        bay.mapview(c,(f-1384)/60,1,d,0,0,ui=0,show_train=False)
    with save(c):
        c.clipPath(gap,sk.ClipOp.kDifference,True)
        path(c,lip,'F7DFC1',0,.81*(1-sm(f,1612,1651)))
        path(c,lip,'FFC29D',1.8,.61*(1-sm(f,1608,1648)))
    # The little vector train keeps moving while the first sleeper comes into view.
    if f<1621:
        with layer(c,1-sm(f,1596,1621)):
            projected_plane(c,Pm,rising_track(f))
            _,ms,_=bay.measures(1)
            bay.metro(c,ms,bay.pts(1)+d,1.,sm(f,1576,1606))
def scene(c,f,m,jitter=(0.,0.)):
    if f<FIRST_RAIL:
        prior_chart(c,f)
        return
    t,view,d,u,a,md=parameters(f)
    im=m.skimage(t,view,d,u,a,md,jitter)
    c.drawImageRect(im,R(0,0,1920,1080),sk.SamplingOptions(sk.FilterMode.kLinear))
    if f<=LAST_PLAN:crossing(c,f,m)
def check():
    for f in [1536,1576,1594,1606,1618,1630,1642,1654,1664,1710,1760,1800,1880,1951,1994,2058]:
        t,v,d,u,a,m=parameters(f)
        points=plane_rect(H.projections(v),rising_track(f))
        x,y=H.project(v,(*H.where(d)[:2],rising_track(f)))
        print(f,round(d,1),tuple(np.round([x,y])),np.max(np.abs(points),axis=0).round(),round(u,2))
    loc=np.array([H.project(shot(f),(*H.where(distance(f))[:2],rising_track(f))) for f in range(1535,2091)])
    dv=np.diff(loc,axis=0)
    print('center speed',np.linalg.norm(dv,axis=1).max(),'acceleration',np.linalg.norm(np.diff(dv,axis=0),axis=1).max())
if __name__=='__main__':
    check()
    if 'story' in sys.argv:
        m=H.Miniature(736,1.23,1536)
        try:
            contact([(f,lambda c,f:scene(c,f,m)) for f in [1536,1584,1603,1617,1634,1662,1719,1800,1994]],'approach',464)
        finally:m.close()
    if 'hero' in sys.argv:
        m=H.Miniature(1920,1.5,2400)
        try:still(lambda c:scene(c,1994,m),'arrival',1920)
        finally:m.close()

