"""Look for contour banding in the interpolating poster type."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
from board import frames
from edit import exposure,shutter
import csv
folder=S/sys.argv[1]
cuts=[1183,1184,1185,1186,1218,1219,1220,1221]
h,w=188,318;g=5
sheet=np.full((4*(h+g)-g,4*(w+g)-g,3),34,np.uint8)
def observe(image,f):
    b=f/(B*FPS);dt=.5/(B*FPS)
    shift=2099.*(out(b+dt,42.,43.92)-out(b-dt,42.,43.92))*exposure(b)
    span=max(3,round(shift*.34))
    # Stay on tall vertical or oblique strokes away from the rolling ball.
    region=(270,774,85,855) if f<1200 else (319,807,851,1594)
    t,d,l,r=region
    gray=cv.cvtColor(image[t:d:3,l:r],cv.COLOR_RGB2GRAY).astype('f')
    mid=gray>178
    rows,cols=np.nonzero(mid[:,1:]!=mid[:,:-1])
    points=np.column_stack([rows,cols])
    points=points[(cols>25)&(cols<r-l-25)]
    if not len(points):return None
    yy,xx=points.T
    valid=np.abs(gray[yy,xx-20]-gray[yy,xx+20])>97.
    xx,yy=xx[valid],yy[valid]
    profiles=gray[yy[:,None],xx[:,None]+np.arange(-span,span+1)]
    first=np.diff(profiles,axis=1)
    second=np.diff(first,axis=1)
    good=np.abs(first.sum(1))>66.
    ratio=np.abs(second).mean(1)/np.maximum(.01,np.abs(first).mean(1))
    return round(shift,2),int(good.sum()),round(float(np.median(ratio[good])),4)

rows=[]
for j,(path,start) in enumerate([(S/'hard-pass'/'handoff.mp4',1170),(folder/'type.mp4',1174)]):
    for index,img in frames(path,[f-start for f in cuts],1920):
        f=start+index
        k=cuts.index(f)
        row=2*(k//4)+j;col=k%4
        x=col*(w+g);y=row*(h+g)
        cx,cy=(473,480) if k<4 else (1107,600)
        sheet[y:y+h,x:x+w]=img[cy-h//2:cy+h//2,cx-w//2:cx+w//2]
        n=shutter(f/(B*FPS),2) if j else (9 if f<1218 else 4)
        stats=observe(img,f)
        if stats is not None:rows.append([f,j,n,*stats])
cv.imwrite(str(folder/'moving-type.png'),sheet[:,:,::-1])
with (folder/'moving-type.csv').open('w',newline='') as fp:
    wr=csv.writer(fp);wr.writerow(['frame','revision','exposures','coverage_px','profiles','gradient_roughness'])
    wr.writerows(rows)
for block in (cuts[:4],cuts[4:]):
    for rev in (0,1):
        nums=[r[-1] for r in rows if r[0] in block and r[1]==rev]
        print('first frame',block[0],'revision',rev,'gradient roughness',round(float(np.median(nums)),4),flush=True)
