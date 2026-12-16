"""Stationary design boards and geometric tests. No movie writer is invoked."""
from paint import *
import film
import headline
import inspect_film
import measure
import signature
import json

def row(c,i,j,t,action,w=474,x=0,y=0,z=None):
    k=w/W if z is None else z
    a,b=w*i+3*(i+1),round(w*9/16)*j+3*(j+1)
    with cropped(c,a,b,w,round(w*9/16)),move(c,a-x*k,b-y*k,k):
        action(c,t)

def silhouette():
    # Compare cut-oriented and letter-oriented staging in a common area.
    s,c=dest(1434,543,0x15161e)
    for i,t in enumerate((1343,1355,1370)):
        for j in range(2):
            def action(c,t):film.relay.passage(c,t,1+j)
            row(c,i,j,t,action,474,610,175,.362)
    write_snapshot(s,D/'proof/last-counter.png')

def controls():
    s,c=dest(1449,819,0x15161e)
    for i,t in enumerate((120,313,383,574,708,844,956,1062,1577)):
        row(c,i%3,i//3,t,film.compose,480)
    write_snapshot(s,D/'proof/controls.png')

def meadow():
    s,c=dest(1449,819,0x15161e)
    for i,t in enumerate((2018,2036,2051,2066,2094,2144,2181,2218,2340)):
        row(c,i%3,i//3,t,film.compose,480)
    write_snapshot(s,D/'proof/course.png')

def single():
    r=film.Raster()
    try:
        # Inspector, single static fibre example at the actual 48 px setting.
        r.still(457)
        print('material control',film.stitch_motion.interval().rows_n,'courses')
    finally:r.close()
    s,c=dest(W,H,0x000000)
    signature.signature(c,signature.LOCK)
    img=s.makeImageSnapshot().toarray()
    bgr=cv2.cvtColor(img,cv2.COLOR_BGRA2BGR)
    print('lock test',inspect_film.inspect_end(bgr))
    assert film.W==W
    out=[]
    for mode in ('preview','master'):
        n=sum(len(film.shutter(i,mode))for i in range(COUNT))
        out.append((mode,n,round(n/COUNT,4)))
    print('temporal plan',out)
    print('layout',headline.slogan().one(21).cx)
def check():
    data=measure.solve()
    (D/'proof/geometry.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf-8')
    print('worst handoff',max(row.get('max_px',row.get('px',0))for row in data['joins'].values()))
    print('closest approach',min(q['approach'][1]for q in data['nose']))
    print('smallest separation after release',min(q['leave'][1]for q in data['nose']))
    print('max support error',max(q['maximum_gap']for q in data['nose']))
    return data
if __name__=='__main__':
    check()
    silhouette()
    controls()
    meadow()
    single()
    if '--audio' in sys.argv:
        import mix,sync,collateral
        collateral.export_outputs()
        mix.full()
        sync.verify(D/'scratch/aac-test.m4a',D/'scratch/test-matches.json',report=D/'scratch/test-search.json')
