"""Numerical checks of contact geometry, typographic transfer and shutter arithmetic."""
from common import *
import numpy as np
from movie import ExposureSum,cv,profile,LENGTH
from design import *
from wetland import active_sheet
import importlib.metadata

def accumulator():
    # A small arbitrary buffer with odd dimensions, deliberately including
    # untouched rows, holes, late growth on both sides and changes on edges.
    src=np.zeros((47,105,4),'u1')
    s=ExposureSum(src)
    rng=np.random.default_rng(42)
    trials=0
    for taps in sorted(set(profile(k)[1] for k in range(LENGTH))):
        for k in range(10):
            start=rng.integers(0,256,src.shape,dtype='u1')
            exact=np.zeros_like(src,dtype='u2')
            if k%3==2:start.fill(0)
            s.begin()
            for j in range(taps):
                np.copyto(src,start)
                n=0 if k==0 or j<k%3 else int(rng.integers(1,12))
                for i in range(n):
                    y=int(rng.integers(0,len(src)))
                    x=int(rng.integers(0,src.shape[1]))
                    if not i and j%2==0:y=0 if j%4 else len(src)-1
                    if i==1:x=src.shape[1]-1
                    src[y:y+1,x:x+3]=rng.integers(0,256,4,dtype='u1')
                exact+=src
                s.accept()
            expected=cv.convertScaleAbs(exact,alpha=1./taps)
            got=s.expose()
            assert np.array_equal(expected,got),(k,taps)
            trials+=1
    return dict(equal_rows=trials,materials=len(active_sheet('wet-glaze',39,25))//6,all_cells=39*25)
def writing():
    tables=[]
    for src,dst,w in ((D,PROM,440),(ORDER2,REQUEST2,440),(LABEL_AGENT,UI_AGENT,474)):
        clauses=transfer.typeset(src,dst,w)
        least=float('inf')
        largest=.0
        shift=0.
        for clause in clauses:
            def area(p):
                return abs(transfer.triangles(p,np.roll(p,1,axis=0)).sum())
            x,y=area(clause.a),area(clause.a+clause.delta)
            assert x>0 and y>0
            values=[area(clause.a+t*clause.delta) for t in (.15,.35,.55,.72,.865)]
            assert min(values)>.67*min(x,y),(clause.char,x,y,values)
            assert max(values)<1.36*max(x,y),(clause.char,x,y,values)
            least=min(least,min(values)/min(x,y))
            largest=max(largest,max(values)/max(x,y))
            shift=max(shift,float(np.max(np.linalg.norm(clause.delta,axis=1))))
        tables.append(dict(text=src.text,contours=len(clauses),minimum_vs_smaller_and_maximum_vs_larger=[round(least,6),round(largest,6)],
                           most_moved_fraction_of_advance=round(shift,7)))
    return tables
def touches():
    change=[]
    for k in range(1519,1647):
        y=page_y(k)
        size=page_size(k)
        org=D.locate(size,X,y)
        target=design_target(k,org,y,size)
        if not change or target!=change[-1][1]:change.append([k,target])
    assert [z[1] for z in change]==[None,5,4,3],change
    tip=probe(HIT)
    rect=span_edges(D.words[JUMP],SIZE,ORIGIN+D.words[JUMP].cx*SIZE,page_y(HIT))
    def inside(t,r):
        x,y,w,h=r
        return float(min(t.x-x,t.y-y,x+w-t.x,y+h-t.y))
    span=inside(tip,rect)
    submit=arm(479.)
    x0=IX+(IW-37.)*K
    y0=IY+(IH-37.)*K
    send_gap=20.*K-hypot(submit.x-x0,submit.y-y0)
    design_gap=inside(probe(ACTIVE_F),(1920.-97.*3.23,458.+6.5*3.23,28.*3.23,28.*3.23))
    assert min(span,send_gap,design_gap)>9.
    return dict(targets=change,clearance=[round(v,3) for v in (span,send_gap,design_gap)])
def timings():
    out={}
    for mode in ('native','proxy','timing'):
        counts=[profile(f,mode)[1] for f in range(LENGTH)]
        out[mode]=dict(histogram={str(t):counts.count(t) for t in sorted(set(counts))},rays=sum(counts))
    return out
def run():
    report=dict(exposure=accumulator(),letters=writing(),pointer=touches(),renderer=timings())
    save('proofs/invariants.json',report)
    print(json.dumps(report,indent=2))
if __name__=='__main__':run()
