"""Short off-axis camera moves across the two hard perspective changes.
The trajectory of the 3D pilot determines sensor position and velocity. Different
views of the road can then share one continuous point of attention.
"""
from pathlib import Path
import math,csv
ROOT=Path(__file__).resolve().parent
FPS=60
BEAT=60./132.
# Beat, offsets in native pixels, slope in pixels per frame, span in frames.
# A positive offset moves the point right or down. The entering shot takes
# equal and opposite compensation. Both sides return to neutral with zero slope.
CUTS=(
 (57.,(39.189508,-31.901830),(3.141855,-2.240513),16.),
 (62.,(-45.641318,-14.784435),(-1.653723,-.963445),16.),
)
def alignment(beat):
    for point,da,dv,length in CUTS:
        t=(beat-point)*(BEAT*FPS)
        u=abs(t)/length
        if u<1.:
            anchor=(1.-u)**2*(1.+2.*u)
            tangent=t*(1.-u)**2
            sign=1. if t<0. else -1.
            return tuple(sign*(x*anchor+m*tangent) for x,m in zip(da,dv))
    return (.0,.0)
def window(beat):
    x,y=alignment(beat)
    return (-x/1920.,y/1080.,1.)
def load(path):
    with open(path,newline='') as f:
        rows=list(csv.reader(f))[1:]
    return {int(float(r[0])):complex(float(r[2]),float(r[3])) for r in rows}
def calibrate(path):
    d=load(path)
    for b,da,dv,h in CUTS:
        i=round(b*BEAT*FPS)
        v0=(d[i-1]-d[i-3])*.5
        v1=(d[i+2]-d[i])*.5
        scale=(d[i]-d[i-1]-v0)*.5
        slope=(v1-v0)*.5
        print(i,'anchor',scale,'slope',slope)
        r=[d[i+j]+complex(*alignment(b+j/(BEAT*FPS))) for j in range(-16,17)]
        print('old step',abs(d[i-1]-d[i]),'new step',abs(r[16]-r[15]))
if __name__=='__main__':calibrate(ROOT/'review'/'strava-v2b-marker.csv')

