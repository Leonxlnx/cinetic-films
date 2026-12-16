"""Track the arrow's complete painted area against the nine fields in Sheets."""
from typecase import *
import gemini, sheet as grid
import json
from timing import CHOOSE, FPS

def distances(n=5):
    page,c=sheet(370.,154.,n)
    c.translate(.0,-140.)
    for j,row in enumerate(DATA[1:],1):
        for k,txt in enumerate(row):
            y=grid.ROW+grid.PITCH*(j+.5)
            right=k==0
            x=grid.COL[k+1]-5.4 if right else grid.COL[k]+5.1
            label(c,txt,x,y+.51,grid.CELL_SIZE,grid.CELL_WEIGHT,W,track=.0,
                  align=1. if right else .0,family=CELL)
    data=(alpha(page)[:,:,0]>82)
    ink=cv.distanceTransform((~data).astype('u1'),cv.DIST_L2,5)/n
    stamp,c=sheet(42.,42.,n)
    gemini.pointer(c,9.,8.,.937,-5.,1.)
    a0,b0=np.nonzero(alpha(stamp)[:,:,0]>46)
    lag=(a0-8*n,b0-9*n)
    def distance(x,y):
        a,b=lag
        a=a+round((y-140)*n);b=b+round(x*n)
        f=ink[a,b]
        return float(np.min(f)),int((f==.0).sum())
    return distance

def positions(t,mode):
    f=ee(33.349,CHOOSE-.083,t)
    x=mix(339.,25.,f)
    y=mix(229.,179.,f)+39.*math.sin(f*PI)
    if mode=='approved':return x,y
    if mode=='natural':return x,y+170.*f**3*(1.-f)
    if mode=='flat':
        # Lower the arrow sooner, then send it up the unprinted margin.
        return x,mix(229.,179.,ee(.45,1.08,f))+22.*math.sin(f*PI)
    if mode=='wrist':
        return x,y+29.7*math.sin(PI*f)*f**1.5
    if mode=='last':
        return x,mix(229.,179.,f**4)+22.2*math.sin(f*PI)
    if mode=='delivery':return grid.approach(f)
    raise ValueError(mode)

def screen(test=False,rate=240):
    distance=distances()
    stamp=np.arange(1998,2082,60./rate)
    cameras=grid.camera()(stamp/FPS)
    report={}
    for mode in (['delivery'] if test else ['approved','natural','flat','wrist','last']):
        q=np.array([positions(t/FPS,mode) for t in stamp])
        delivery=(q-cameras[:,:2])*cameras[:,2:]+np.array([960.,540.])
        speed=np.linalg.norm(np.diff(delivery,axis=0),axis=-1)*rate/FPS
        accel=np.linalg.norm(np.diff(delivery,2,axis=0),axis=-1)*(rate/FPS)**2
        readings=np.array([distance(*coord) for coord in q])
        gap=readings[:,0];overlap=readings[:,1]
        scales=cameras[:,2]
        native=gap*scales
        leaks=stamp[overlap>0]
        record=dict(min_gap_native=round(float(native.min()),2),frame=float(stamp[native.argmin()]),
                    peak_speed_px_per_frame=round(float(speed.max()),3),peak_acceleration=round(float(accel.max()),3),
                    pointer_peak_y=round(float(q[:,1].max()),2),max_overlap_samples=int(overlap.max()),
                    frames_clipping_at_60fps=sorted(int(v) for v in leaks if v==round(v)))
        print(mode,record,flush=True)
        report[mode]=record
    dst=D/'cache'/('brush-final.json' if test else 'brush-variants.json')
    dst.write_text(json.dumps(report,indent=2)+'\n','utf8')
    return report
if __name__=='__main__':screen('--delivery' in sys.argv)

