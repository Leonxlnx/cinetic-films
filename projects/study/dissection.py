"""Independent checks for the two turns and the four-piece construction."""
from crossing import *
from itertools import combinations
import json
def axis(p,q):
    return p[1]-q[1],q[0]-p[0]
def interval(points,v):
    values=[v[0]*x+v[1]*y for x,y in points]
    return min(values),max(values)
def assert_disjoint(first,second):
    # Convex polygons share zero area exactly when one edge normal
    # separates their interiors. Touching along a whole side is fine.
    for obj in [first,second]:
        for p,q in zip(obj,obj[1:]+obj[:1]):
            n=axis(p,q)
            a,b=interval(first,n)
            c,d=interval(second,n)
            if min(b,d)-max(a,c)<1.e-10:return
    raise AssertionError((first,second))
def metric(points):
    return sorted(round((x-r)**2+(y-s)**2,9) for (x,y),(r,s) in combinations(points,2))
def total(points):
    return .5*sum(x*v-y*u for (x,y),(u,v) in zip(points,points[1:]+points[:1]))
def separation():
    # Each projection is affine in the translation parameters. Its worst
    # value on a box is attained at a vertex. The axes below therefore
    # certify *all* positions in both moves, including subframe exposure.
    initial=[(0,1,(1,0)),(0,2,(4,3)),(0,3,(1,0)),
             (1,2,(0,1)),(3,1,(3,-4)),(3,2,(0,1))]
    final=[(0,1,(1,0)),(0,2,(4,3)),(0,3,(4,3)),
           (1,2,(0,1)),(3,1,(3,-4)),(3,2,(4,3))]
    events=[]
    for poses,axes in [([(a,b,0) for a in range(2) for b in range(2)],initial),
                       ([(1,1,d) for d in range(2)],final)]:
        for i,j,n in axes:
            minima=[]
            for args in poses:
                v=layout(*args)
                l=interval(vertices(v[i]),n)[1]
                r=interval(vertices(v[j]),n)[0]
                assert r>=l
                minima.append(r-l)
            events.append(dict(pair=[i,j],axis=n,minimum=min(minima)))
    return events
def turns():
    import mint
    from rig import world
    result=[]
    pose=layout()
    for i,phase,items,rx,ry,lift in [(0,mint.SPIN_A,[(2,0)],14.,16.,1.32),
                                      (1,mint.SPIN_B,[(0,1),(2,3)],-21.,9.,1.49)]:
        # |sin(angle)| <= |angle|. All points stay within 1.5 by 2 from
        # the pivot. Thus every point's height is at least this positive
        # multiplier times the common lift profile sin(pi * progress).
        floor=lift-1.5*abs(radians(ry))-2.*abs(radians(rx))
        assert floor>.4
        clearance=9999.
        pose_error=0.
        for j in range(1001):
            t=mix(*phase,j/1000.)
            p=mint.advance(t)[i]
            transform=mint.rotate(p,i)
            cam=mint.angle(t)
            for source,target in items:
                q=world(transform,vertices(pose[source]))
                spans=np.sum((q-np.roll(q,1,axis=0))**2,axis=1)
                assert np.allclose(sorted(spans),[9.,16.,25.])
                uv=cam.corners(q)
                clearance=min(clearance,uv.min(),1920.-uv[:,0].max(),1080.-uv[:,1].max())
                if 0.<p<1.:
                    assert q[:,2].min()>=floor*sin(pi*p)-1.e-9
                    assert q[:,2].min()-min(.113,q[:,2].min()*.96)>0.
                else:
                    exact=vertices(pose[source if p==0 else target])
                    error=float(np.max(np.abs(q[:,:2]-exact)))
                    pose_error=max(pose_error,error)
                    assert error<1.e-10
        result.append(dict(turn=i+1,source_destination=items,plane_bound=floor,screen_margin=float(clearance),
                           samples=1001,maximum_landing_error=pose_error))
    return result


def rectangle(x,y,X,Y):return [(x,y),(X,y),(X,Y),(x,Y)]
def shear3(x,y):return x,y+4.-4.*x/3.
def shear4(x,y):return 3.+x-.75*y,3.+y
def tilt(u,v):return 3.+.8*u-.6*v,.6*u+.8*v
def ribbon(a,b,z):
    # The source of a revealed piece is precisely the part of its image
    # removed by the moving triangle. Only the two linear maps change.
    if z==0.:
        w=4.*b;h=3.*(1.-a)
        if h>0.:yield '3',rectangle(0.,0.,3.,h)
        if h<3.:yield '3',[shear3(*q) for q in rectangle(0.,h,3.,3.)]
        if w<4.:yield '4',[(x+3.,y+3.) for x,y in rectangle(w,0.,4.,4.)]
        if w>0.:yield '4',[shear4(*q) for q in rectangle(0.,0.,w,4.)]
        return
    assert a==b==1.
    # In the tilted basis the last triangle is a tent. As its horizontal
    # edge advances, a length of white is recovered on one side at exactly
    # the rate it disappears on the other. The unit preserving shears are
    # obtained by subtracting the height of that tent from each column.
    for name,l,r,h,k in [('3',.0,1.8,.0,2.4),('4',1.8,5.,2.4,.0)]:
        v=5.*z
        yield name,[tilt(*q) for q in rectangle(l,.0,r,v)]
        if z<1.:
            yield name,[tilt(x,y) for x,y in [(l,v+h),(r,v+k),(r,5.+k),(l,5.+h)]]
def verify_patches():
    maxima={'3':0.,'4':0.};checks=poses=0
    for i in range(1201):
        a,b,z,_=timing(2.+i*.0025)
        ledger={k:0. for k in maxima}
        occupied=[vertices(piece) for piece in layout(a,b,z)]
        for label,patch in ribbon(a,b,z):
            A=total(patch)
            if A<1.e-12:continue
            occupied.append(patch);ledger[label]+=A
            for x,y in patch:assert -.0000001<x<7.0000001 and -.0000001<y<7.0000001
        for key in maxima:
            maxima[key]=max(maxima[key],abs(ledger[key]-int(key)**2))
        for p,q in combinations(occupied,2):
            assert_disjoint(p,q)
            checks+=1
        poses+=1
    assert max(maxima.values())<1.e-9
    return dict(poses=poses,checks=checks,largest_area_error=maxima)

def verify():
    corners=[(3.,0.),(7.,3.),(4.,7.),(0.,4.)]
    metrics=metric(corners)
    assert metrics==[25.,25.,25.,25.,50.,50.] and total(corners)==25.
    fixed=[[(0.,0.),(3.,0.),(3.,3.),(0.,3.)],[(3.,3.),(7.,3.),(7.,7.),(3.,7.)]]
    assert list(map(total,fixed))==[9.,16.]
    # Times range from well before the first movement to the full stop.
    checks=0
    for j in range(6001):
        a,b,z,_=timing(1.98+j/2000.)
        geom=[vertices(v) for v in layout(a,b,z)]
        assert all(metric(g)==[9.,16.,25.] and abs(total(g)-6.)<1.e-9 for g in geom)
        assert all(0.<=x<=7. and 0.<=y<=7. for g in geom for x,y in g)
        if a==0. and b==0. and z==0.:geom+=fixed
        if z==1.:geom.append(corners)
        if z>0:assert a==b==1.
        for x,y in combinations(geom,2):
            assert_disjoint(x,y);checks+=1
    det=[float(np.linalg.det(mat)) for mat in [[[1.,0.],[-4./3.,1.]],[[1.,-.75],[0.,1.]],[[.8,-.6],[.6,.8]]]]
    assert all(abs(n-1.)<1.e-8 for n in det)
    return dict(samples=6001,sampling_seconds=.0005,interior_tests=checks,overlaps=0,
                axes=separation(),assembly=turns(),patches=verify_patches(),
                outer_area=49.,piece_area=6.,copies=4,uncovered_area=25.,
                first_white_areas=[9.,16.],last_white_polygon=corners,
                last_squared_distances=metrics,unit_transform_determinants=det)
if __name__=='__main__':
    data=verify()
    print(data)
    (S/'geometry.json').write_text(json.dumps(data,indent=2))
