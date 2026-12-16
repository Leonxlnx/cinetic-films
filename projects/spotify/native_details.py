"""Inspect what survived the final encode, independently of the camera transforms.

All positions are observations on decoded pixels. A template peak can move a
pixel or two with antialiasing and perspective. Keep the actual scores.
"""
from common import *
import subprocess as sp
from playback_check import FORMATS

COVERS=[
    ('Player to Pool','pool',range(250,260),(112,281,585,706),range(158,225,3)),
    ('Library to Night Swim','swim',range(729,739),(192,414,792,850),range(165,252,4)),
    ('Pool before Arena','pool',range(1114,1132),(225,294,643,725),range(189,224,2)),
    ('Player to Arena','arena',range(2247,2263),(155,377,626,773),range(133,167,2))
]
HEAD=[1575,1587,1601,1620,1629,1634,1670,1695,1746,1772,1786,1800,1834,1856,1865,1880]
WATER=range(2019,2032)
FRAMES=set(HEAD)|set(WATER)|set(f for _,_,frames,_,_ in COVERS for f in frames)

@lru_cache(maxsize=3)
def plate(name):
    return cv.imread(str(H/'media'/(name+'.png')),cv.IMREAD_GRAYSCALE)
@lru_cache(maxsize=120)
def chip(name,n):
    return cv.resize(plate(name),(n,n),interpolation=cv.INTER_AREA)
def locate(bgr,name,rect,widths):
    x,y,x1,y1=rect
    gray=cv.cvtColor(bgr[y:y1,x:x1],cv.COLOR_BGR2GRAY)
    peak=None
    for n in widths:
        response=cv.matchTemplate(gray,chip(name,n),cv.TM_CCOEFF_NORMED)
        _,score,_,(u,v)=cv.minMaxLoc(response)
        if peak is None or score>peak[0]:
            peak=(score,x+u+n*.5,y+v+n*.5,n)
    score,px,py,n=peak
    return dict(x=px,y=py,span=n,score=round(float(score),4))
def head_position(bgr):
    # The white line is taller than any text or icon. A curve can split it.
    mask=cv.inRange(bgr,(232,232,232),(255,255,255))
    count,labels,info,centers=cv.connectedComponentsWithStats(mask,8)
    candidates=[]
    for i in range(1,count):
        x,y,w,h,area=[int(t) for t in info[i]]
        if h>=82 and h>=w*5 and area>=h*1.1:
            candidates.append((h,i,x,y,w))
    if not candidates:return None
    h,i,x,y,w=max(candidates)
    vy,vx=np.where(labels[y:y+h,x:x+w]==i)
    slope,intercept=np.polyfit(vy+y,vx+x,1)
    return dict(x_at_540=round(float(slope*540+intercept),2),height=h,slope=round(float(slope),5),nearby_lines=len(candidates))
def disc_position(bgr):
    # Fit the upper rim on both sides of the actual cut. The pool deck partly
    # covers the lower semicircle and the stadium covers a different part.
    c=bgr[12:148,555:1060].astype('int16')
    b,g,r=cv.split(c)
    orange=(r>194)&(r-b>50)&(r-g>38)
    points=[]
    for i,line in enumerate(orange):
        xx=np.nonzero(line)[0]
        if len(xx)<40:continue
        points.extend([(xx[0]+555.,i+12.),(xx[-1]+555.,i+12.)])
    if len(points)<6:return None
    x,y=np.asarray(points).T
    for _ in range(3):
        q=np.stack([2*x,2*y,np.ones_like(y)],axis=1)
        p=np.linalg.lstsq(q,x*x+y*y,rcond=None)[0]
        cx,cy,k=p
        radius=np.sqrt(max(0.,k+cx*cx+cy*cy))
        good=np.abs(np.hypot(x-cx,y-cy)-radius)<2.5
        if good.sum()<30:break
        x,y=x[good],y[good]
    return dict(x=round(float(cx),2),y=round(float(cy),2),radius=round(float(radius),2),rim_samples=len(x))
class Inspect:
    def __init__(self):
        self.covers={cue:[] for cue,*_ in COVERS}
        self.head=[];self.shore=[];self.previous=None
    def add(self,n,bgr):
        for cue,name,frames,rect,widths in COVERS:
            if n not in frames:continue
            observation=locate(bgr,name,rect,widths)
            self.covers[cue].append(dict(frame=n,**observation))
        if n in HEAD:self.head.append(dict(frame=n,detected=head_position(bgr)))
        if n in WATER:
            gray=cv.cvtColor(bgr,cv.COLOR_BGR2GRAY)
            delta={}
            if self.previous is not None:
                d=cv.absdiff(gray,self.previous)
                delta={'above':round(float(d[:580].mean()),4),'water':round(float(d[630:].mean()),4)}
            self.previous=gray
            self.shore.append(dict(frame=n,disc=disc_position(bgr),gray_delta=delta))
    def write(self,dest):
        result=dict(units='Physical output pixels. Template matches include compression and perspective error.',
                    artwork=self.covers,playhead=self.head,change_of_light=self.shore)
        Path(dest).write_text(json.dumps(result,indent=2))
        return result

def frame_crcs(path):
    command=['ffmpeg',*FORMATS,'-i',str(path),'-map','0:v:0','-an','-sn',
             '-fps_mode','passthrough','-pix_fmt','yuv420p','-c:v','rawvideo','-threads','1',
             '-f','framecrc','pipe:1']
    data=sp.check_output(command).decode('ascii')
    values=[]
    for row in data.splitlines():
        if not row or row[0]=='#':continue
        parts=[s.strip() for s in row.split(',')]
        if len(parts)<6 or int(parts[4])!=1920*1080*3//2:raise ValueError('Unexpected decoded frame',row)
        values.append(parts[5])
    return values
def compare_assembly(movie,parts):
    """Compare every decoded YUV checksum across the no-reencode join."""
    guard.budget(H,11)
    expected=[]
    spans=[]
    for p in parts:
        frames=frame_crcs(p)
        spans.append(len(frames))
        expected.extend(frames)
    actual=frame_crcs(movie)
    if len(actual)!=2700 or len(expected)!=len(actual):
        raise RuntimeError('Decode count mismatch',len(actual),len(expected))
    if actual!=expected:
        raise RuntimeError('Picture changed during assembly',[k for k,(a,b) in enumerate(zip(expected,actual)) if a!=b][:12])
    record=dict(compared_frames=len(actual),changed_frames=0,chapter_sizes=spans,
                crc_list_sha256=hashlib.sha256(('\n'.join(actual)+'\n').encode()).hexdigest())
    print('Native YUV comparison',record,flush=True)
    return record
