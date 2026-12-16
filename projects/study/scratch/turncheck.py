"""Independent measurement of the three page reveals."""
import sys
from pathlib import Path
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import json
from scipy.optimize import brentq
from openbook import *
def transformed(t):
    x,y,z=book(t)
    a=ease(t,40.021,40.748,1.763)
    p,q,r=final_words()
    source=transform(textshape('mode','Book',-.017),
                x+(54.+width('Study ',63.,'Book',-.017)-.017*63.)*z,y+.367*63.*z,z*63./2048.)
    mode=sk.Path()
    if not source.interpolate(q,1.-a,mode):raise ValueError()
    return mode
def distance(shape,x,y,h,s):
    frame=sk.Matrix.MakeAll(1.,-s/h,s*y/h-x,0.,1.,0.,0.,0.,1.)
    temp=sk.Path()
    shape.transform(frame,temp)
    return float(temp.computeTightBounds().right())
def mark(t,k):
    x,y,h,u,v,H,d,lean=sheet_pose(t)
    if k==0:return distance(transformed(t),u,v,H,lean)
    if k==1:return -(x-lean*y/h)
    r=final_words()[2]
    shift=69.*(1.-arrival(t,40.769,FINAL,2.527))
    return distance(r,x,y-shift,h,lean)
def check(path):
    doc=json.loads(Path(path).read_text())
    times={q['action']:q for q in doc['contacts']}
    events={}
    for k,(action,begin,end,why) in enumerate((
        ('Book',40.483,40.629,'The white ink in the interpolated word mode clears the lifted edge.'),
        ('Page',40.751,40.889,'The first white corner of paper is visible at upper left.'),
        ('ChatGPT',41.204,41.315,'The entire moving title in ChatGPT clears the trailing blue edge.'))):
        t=brentq(lambda p:mark(p,k),begin,end)
        row=times[action]
        peak=(row['attack_sample']+row['dry']['relative_samples']['peak'])/48000.
        entry={'event':why,'visual_time_s':float(t),'visual_frame':t*60.,
            'audio_peak_s':peak,'peak_offset_ms':(peak-t)*1000.}
        events[action]=entry
        print(action,entry)
    return {'sha256':doc['sha256'],'reveals':events}
if __name__=='__main__':
    out=check(sys.argv[1])
    if len(sys.argv)>2:Path(sys.argv[2]).write_text(json.dumps(out,indent=2))
