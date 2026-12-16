"""Audit which part of each printed square is visible through the two moves."""
import sys
from pathlib import Path
BASE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(BASE))
from dissection import *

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
def diagnostic(c,t):
    # The hairlines reconnect along the diagonal. The blue overlays are
    # a diagnostic identifying the origins of the white areas.
    a,b,z,s=timing(t)
    c.clear(color(PAPER))
    xf(c,524.,104.)
    u=124.
    register(c,u,a,b,z,t*1.263,s,0,.4,.4,1.)
    for name,points in ribbon(a,b,z):
        q=polygon([(x*u,y*u) for x,y in points])
        shade=0x17AABA if name=='3' else 0x2545CA
        c.drawPath(q,paint(shade,.17))
        c.drawPath(q,stroke(None,shade,.95,3.8))
    c.restore()
if __name__=='__main__':
    data=verify_patches()
    print(data)
    (S/'partition.json').write_text(json.dumps(data,indent=2))
