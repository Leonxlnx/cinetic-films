"""Measure the slit in camera space, in native pixels, before rendering.

The reference points live on the two paths of the official logo. We follow
the actual sampled grid of each blade, including the perspective and the
small camber at the free edge. A perfectly flat 45° plane would give the
wrong time for the contact.
"""
from pathlib import Path
import math,sys,json
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import numpy as np
from motion import STILL
from garden import ORGANS
from vector import smooth
from experience import closeup_pose,finished_pose,layout
from studio import FULL_BOX,SCALE,FULL,revised_phase,edited_pose,published_window
from transport import FOOT_BOX,FOOT_Z,mechanism,CONTACT,LANDING
from opening import TARGET
from functools import lru_cache

# Center of the two opposite diagonals, in 147 by 70 SVG coordinates.
SCALE_V=252./147.
MID=(147.-70.)*.5
CENTER_X=960.+MID*SCALE_V
HALF=(156.953-137.156)*.5*SCALE_V/math.sqrt(2.)

@lru_cache(maxsize=256)
def slit(f):
    p=closeup_pose(f)
    _,gap,bend,tilt=p.exhibit
    # Match the exact indexed samples at x=0 on the two actual grids.
    n=ORGANS[0][1]
    result=[]
    for i,side in enumerate((-1.,1.)):
        t=np.linspace(0.,1.,n+1)
        x=side*((t-.5)*6.92+bend)
        phase=i*5.+.562*p.time
        rim=.039*np.sin(2.449*x+phase)-.077*x+.068*x*x
        rim+=.012*np.sin(6.7*x+i*4.)+.0038*np.sin(19.*x+i*3.)
        rim*=(.197+.803*smooth(.01,.536,gap))*(1.-smooth(.72,1.58,gap))
        y=side*(gap+rim)
        z=.246*math.cos(1.53)+.245*np.cos(1.134*x+.33*phase)
        z+=.124*np.sin(2.337*x+i)
        z+=.188*(.8+.41*np.cos(5.228*x+phase))
        z+=side*.273*(1.-smooth(.028,.417,gap))
        scale=540.*p.distance/(p.distance-z)/p.field
        # Rotate into the coordinate system of the original black slash.
        cs=math.cos(tilt-math.pi*.25);sn=math.sin(tilt-math.pi*.25)
        along=(x*cs-y*sn)*scale
        normal=(x*sn+y*cs)*scale
        if side<0.:along=along[::-1];normal=normal[::-1]
        assert np.all(np.diff(along)>0)
        result.append((along,normal))
    return result

def at(frame,span):
    return tuple(np.interp(span,a,n) for a,n in slit(frame))

def svg_to_camera(x,y):
    # Positive x to viewer's right. In the logo, positive y is downward.
    X=(x-112.)*SCALE_V
    Y=(35.-y)*SCALE_V
    return (X+Y)/math.sqrt(2.),(Y-X)/math.sqrt(2.)

def match_control():
    arr=[]
    for f in (1357,1358,1365,1386,1408,1415,1416,1417):
        a,b,x,y,r=mechanism(f)
        wide_x=FULL_BOX[0]+SCALE*FULL.dot(revised_phase(f))
        wide_y=FULL_BOX[1]+SCALE*FULL.base
        hand=FOOT_BOX[0]+FOOT_Z*FULL.dot(revised_phase(f))
        distance=math.hypot(wide_x-x,wide_y-y)
        arr.append(dict(frame=f,x=round(x,3),y=round(y,3),
            dx_rail=round(hand-x,3),dist_wide=round(distance,3)))
    assert arr[-2]['x']==round(CONTACT,3) and arr[-2]['y']==round(LANDING,3)
    assert arr[-3]['dist_wide']<1.
    end=published_window(1884.)
    full=finished_pose(1884.)
    for attr in ('field','cy','yaw','elev','time','open'):
        assert abs(getattr(end[1],attr)-getattr(full,attr))<1e-6
    # The actual scripted site keeps its slider centered after reflow.
    test=[]
    for f,w,h in ((1884.,390.,844.),(2118.,1440.,810.)):
        width,factor,v=layout(f)
        assert abs(width/factor-w)<1e-6
        assert abs(v.h-h)<1e-6
        from site_art import View
        normal=View(w,h)
        for key in ('head','base','rail','icon_distance'):
            mismatch=abs(getattr(normal,key)-getattr(v,key))
            test.append(mismatch)
            if mismatch>1e-5:raise AssertionError((key,f,mismatch))
    return arr

def image_checks(tag):
    """Measure ink registration and apex movement on private native stills."""
    import cv2 as cv
    cv.setNumThreads(1)
    guard.budget(P,10)
    read=lambda f:cv.imread(str(P/'review'/f'{tag}-{f}.jpg'))
    def amount(image):
        return np.maximum(0.,158.-cv.cvtColor(image,cv.COLOR_BGR2GRAY).astype(np.float32))
    y0,y1=451,567
    x0,x1=1102,1406
    padding=38
    old=read(430);new=read(431)
    previous=amount(old[y0:y1,x0:x1])
    fresh=amount(new[y0-padding:y1+padding,x0-padding:x1+padding])
    matrix=cv.matchTemplate(fresh,previous,cv.TM_CCORR_NORMED)
    _,best,_,pos=cv.minMaxLoc(matrix)
    delta=pos[0]-padding,pos[1]-padding
    result=dict(normalized_peak=round(best,6),delta=delta)
    tiles=[]
    for im in (old,new):
        tile=im[y0-47:y1+47,x0-100:x1+100]
        tiles.append(cv.copyMakeBorder(tile,3,3,3,3,cv.BORDER_CONSTANT,value=(32,32,32)))
    cv.imwrite(str(P/'review'/f'{tag}-contact.png'),np.vstack(tiles))
    print('Editor to initial impression',result,flush=True)
    bounds=[]
    for n in (595,596):
        im=read(n)
        mask=(np.min(im,axis=2)<230).astype(np.uint8)
        mask=cv.morphologyEx(mask,cv.MORPH_CLOSE,np.ones((9,9),np.uint8))
        x,y,w,h=cv.boundingRect(mask)
        strip=[]
        for i in [3,20,45,95,170,330,490,630]:
            if y+i>=mask.shape[0]:continue
            pixels=np.where(mask[y+i])[0]
            if not len(pixels):continue
            left,right=map(int,(pixels[0],pixels[-1]))
            strip.append(dict(depth=i,x=(left+right)*.5,width=right-left+1))
        info=dict(frame=n,box=[x,y,w,h],strip=strip)
        bounds.append(info)
        print('Apex',info,flush=True)
    result['contours']=bounds
    (P/'review'/f'{tag}-contact.json').write_text(json.dumps(result,indent=2))
    return result

def main():
    span=np.linspace(-24.,24.,25)
    marks=np.array([svg_to_camera(x,y) for x,y in (
        (0.,14.),(56.,14.),(70.,14.),(70.,60.1562),(60.1562,70.),(77.,14.),(77.,50.3125),
        (96.6875,70.),(133.,70.),(147.,56.),(147.,19.6875),(127.312,0.),(91.,0.))])
    first=None;unmasked=None;complete=None
    records=[]
    for f in range(2470,STILL+1):
        a,b=at(f,span)
        left,right=at(f,marks[:,0])
        clearance=float(min(np.min(marks[:,1]-left),np.min(right-marks[:,1])))
        open_min=float(np.min(b-a))
        open_max=float(np.max(b-a))
        inside=float(min(np.min(a+HALF),np.min(HALF-b)))
        if first is None and open_max>0:first=f
        if unmasked is None and open_min>0 and inside<0:unmasked=f
        if complete is None and clearance>8.:complete=f
        records.append(dict(frame=f,opening_center=round(float((b-a)[12]),3),
            opening_min=round(open_min,3),opening_max=round(open_max,3),
            to_slash=round(inside,3),outside_mark=round(clearance,3)))
    # Geometry is used as design evidence. The final plate still needs a
    # pixel-level check, including the lens kernels at the outer corners.
    info=dict(slash_half_px=round(HALF,3),logo_x=CENTER_X,visible=first,
              escapes=unmasked,clear=complete,control=match_control(),diagonal=records)
    (P/'review'/'registration.json').write_text(json.dumps(info,indent=2))
    print('Opening near slash',first,'escape',unmasked,'complete +8px',complete)
    for k in (2504,2505,2513,2516,2520,2526,2533,2540,2554,2557,2558,2585):print(records[k-2470])
    print('Control',info['control'])
    assert records[2504-2470]['opening_max']<0
    assert records[2558-2470]['outside_mark']>8.
if __name__=='__main__':
    main()
    if '--margin' in sys.argv:
        from still_review import take
        take(sys.argv[1],[0,26,118,171,430,431,518,579,589,595,596,1299,1358,1650,2037,2469])
    if len(sys.argv)>1:image_checks(sys.argv[1])
    if '--optical' in sys.argv:
        import anatomy
        original=anatomy.SPOTS
        anatomy.SPOTS=[(2037,1105,617,114,86),(2037,855,432,114,86),(2258,943,480,114,86),
                       (2078,917,579,114,86)]
        try:anatomy.run('contact-depth')
        finally:anatomy.SPOTS=original
