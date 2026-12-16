"""Native-letter clearance at eight samples per video position.

The receiver lands only on the dot at the end of the pressure stroke.
Keep the rest of the text clear at all times. None of the letter contours
below is simplified to its bounding rectangle.
"""
from inscribe import *
import json
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
DENSITY = 3.
CANVAS=(435.,548.,980.,450.)

def clearance_map(i):
    x,y,w,h=CANVAS
    s,c=page(w,h,DENSITY,BLACK)
    with save(c,X0-x,Y0-y,Z0):
        mark(c,LEFT_EDGE[i].path,WHITE)
    if i==2:
        # Only the existing dot is targeted. The stem stays in the test.
        disc(c,DOT[0]-x,DOT[1]-y,6.17,BLACK)
    mask=np.array(np.asarray(s.makeImageSnapshot())[:,:,0]<108.,np.uint8)
    return cv2.distanceTransform(mask,cv2.DIST_L2,cv2.DIST_MASK_PRECISE)/DENSITY

def verify():
    static=[clearance_map(i) for i in range(3)]
    smallest=[(1e9,0.)]*3
    count=0
    frames=np.arange(2133.,2303.,1./8.)
    for t in frames:
        p=pressure(t)
        if p is None:continue
        pos,normal,radius,d=p
        if t>=2294.1:
            hit=swing(t,2294.1,2296.9,.51,1.52,1.81)*ease(t,2303.,2296.9)
            radius=np.r_[radius,4.76+10.54*hit]
            pos=np.vstack((pos,np.array(DOT)-[0.,max(0.,hit*10.54-1.6)]))
        count+=len(radius)
        for i,arr in enumerate(static):
            x0,y0,_,_=CANVAS
            x=np.rint((pos[:,0]-(i-1)*space(t)-x0)*DENSITY-.5).astype('i')
            y=np.rint((pos[:,1]-y0)*DENSITY-.5).astype('i')
            assert x.min()>=0 and x.max()<arr.shape[1]
            assert y.min()>=0 and y.max()<arr.shape[0]
            m=float(np.min(arr[y,x]-radius))
            if m<smallest[i][0]:smallest[i]=(m,float(t))
    # Once the brush has disappeared only the shrinking contact remains.
    # Measure that contact against all three pieces through the final lift.
    for t in np.arange(2298.,2303.,.125):
        hit=ease(t,2303.,2296.9)
        x0,y0,_,_=CANVAS
        x=round((DOT[0]-x0)*DENSITY-.5)
        y=round((DOT[1]-max(0.,hit*10.54-1.6)-y0)*DENSITY-.5)
        radius=4.76+10.54*hit
        m=float(static[2][y,x]-radius)
        if m<smallest[2][0]:smallest[2]=(m,float(t))
    report=dict(count_per_edge=count,native_samples_per_axis=DENSITY,
        timeline_samples=len(frames),target_dot=DOT,clearance_px=smallest,
        locked_read_clearance_px=smallest[:2])
    (EX/'clearance.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf8')
    print(report)
    return report

if __name__=='__main__':verify()
