"""Rectify the delivered selector through the same perspective as the handset.

A registered blue lens and three persistent marks are tested from the moment
the controls are large enough to read until the camera dives into the glyph.
"""
from pathlib import Path
import sys,argparse,json,math
BASE=Path(__file__).resolve().parent
sys.path.insert(0,str(BASE.parent))
from guard import gentle,budget
gentle()
from cut import TAP,T,R,project,s
from readability import Titles
from vision import sample
from dailies import decoded,info
from PIL import Image,ImageDraw
import cv2 as cv
import numpy as np
cv.setNumThreads(2)

class Gate:
    def __init__(self,width):
        self.body=Titles(width).camera
        self.body.phone=self
        self.width=width
        self.height=width*9//16
    def draw(self,t,contact,loc=(0,0,0),aim=(320,1067),tilt=(0,0,0),height=4.2,distance=14,light=1.):
        self.slide=s(t-contact,-.012,.334)
        self.x=154.+332.*self.slide
        transform=T(*loc)@R(*tilt)@T((320-aim[0])*.0125,(aim[1]-660)*.0125,0.)
        local=np.array([[.0125,0.,-4.],[0.,-.0125,8.25],[0.,0.,0.],[0.,0.,1.]],np.float64)
        screen=np.array([[self.width*.5,0.,0.,self.width*.5-.5],[0.,-self.height*.5,0.,self.height*.5-.5],[0.,0.,0.,1.]])
        self.h=screen@project(height,distance)@T(0.,0.,-distance)@transform@local
    def rectify(self,k,rgb):
        self.body.expose(k/60.)
        shift=np.array([[1.,0.,80.5],[0.,1.,1018.5],[0.,0.,1.]],np.float64)
        im=cv.warpPerspective(rgb,self.h@shift,(480,160),flags=cv.INTER_LINEAR|cv.WARP_INVERSE_MAP)
        return im

def measure(rect,k,expected):
    # Detection uses only the displayed pixels. The shape, slide curve and
    # timing are consulted independently for the reported expected position.
    part=rect[:97,:,:].astype('i2')
    yr,xr=np.mgrid[0:97,0:480] + .5
    x=xr+80.
    y=yr+1018.
    edge=np.hypot(np.maximum(0.,np.abs(x-320.)-178.56),y-1067.)
    a,b,c=np.moveaxis(part,-1,0)
    cyan=(c>163)&(b>104)&(a<149)&((c-a)>79)&(edge<38.3)
    # Track one filled area. A fingertip reflection at the far shoulder
    # can also be cyan, so measure every other island independently.
    _,islands,stats,centers=cv.connectedComponentsWithStats(
        cyan.astype('u1'),connectivity=8)
    order=np.argsort(stats[1:,cv.CC_STAT_AREA])[::-1]+1
    other=[dict(area=int(stats[z,cv.CC_STAT_AREA]),x=round(float(centers[z,0]+80.5),2),
                y=round(float(centers[z,1]+1018.5),2)) for z in order[1:]]
    if len(order):cyan=islands==order[0]
    limits=[]
    # The moving boundary is briefly occluded by the white heads at 620
    # and 630. Read both symmetric shoulders beyond the icon silhouettes.
    distance=np.abs(y[:,0]-1067.)
    for row in np.where((distance>=20.)&(distance<=28.))[0]:
        on=np.flatnonzero(cyan[row])
        if len(on)>20:limits.append(((on[0]+on[-1]+1)*.5+80.,on[-1]-on[0]+1))
    found,width=(np.median(limits,axis=0).tolist() if limits else (None,None))
    light=np.min(part,axis=2)
    bright=(light>221)&(edge<30.0)&(np.abs(y-1067.)<24.)
    groups=[]
    for px in (154.,320.,486.):
        mask=(abs(x-px)<25.)&bright
        groups.append(int(np.count_nonzero(mask)))
    unexpected=int(np.count_nonzero(bright&(abs(x-154.)>26.)&(abs(x-320.)>26.)&(abs(x-486.)>26.)))
    area=int(cyan.sum())
    return dict(frame=k,expected=round(expected,3),observed=found,
        residual=round(found-expected,3) if found is not None else None,
        width=width,area=area,marks=groups,elsewhere=unexpected,reflections=other)

def inspect(row):
    flags=[]
    if row['residual'] is None or abs(row['residual'])>3.:flags.append('lens')
    if min(row['marks'])<25:flags.append('missing mark')
    if row['elsewhere']>30:flags.append('extra mark')
    if sum(f['area'] for f in row['reflections'])>row['area']*.035:flags.append('extra lens')
    return flags

def controls(rect,k,expected):
    """Known faults in memory, never written to the picture."""
    move=rect.copy()
    move[:97,13:161]=np.roll(move[:97,13:161],9,axis=1)
    miss=rect.copy()
    miss[21:74,215:265]=miss[21:74,183:184]
    copy=rect.copy()
    copy[21:74,133:183]=rect[21:74,215:265]
    double=rect.copy()
    double[30:68,290:322]=[25,167,228]
    out={}
    for label,chip in [('intact',rect),('lens',move),('missing mark',miss),('extra mark',copy),('extra lens',double)]:
        row=measure(chip,k,expected)
        flags=inspect(row)
        out[label]=dict(flags=flags,observation=row)
        if (flags if label=='intact' else label not in flags):raise AssertionError((label,row))
    return out

def board(items,path):
    rows=math.ceil(len(items)/3)
    view=Image.new('RGB',(3*488+8,rows*191+8),(13,14,18))
    p=ImageDraw.Draw(view)
    for i,(rect,q) in enumerate(items):
        x=8+i%3*488;y=8+i//3*191
        view.paste(Image.fromarray(rect),(x,y))
        val=q['observed']
        p.text((x+1,y+165),f"f{q['frame']}      blue center {val}      expected {q['expected']}",fill=(197,204,217))
    view.save(path,compress_level=2)

def run(source,folder,offset=0,width=1920):
    gate=Gate(width)
    frames=range(550,651)
    selected={553,607,613,615,617,619,620,621,623,625,627,629,630,631,633,635,638,650}
    samples=[];log=[];tests={}
    movie_width=info(source)[0]['width']
    if movie_width==width:
        iterator=decoded(source,frames.start-offset,frames.stop-offset)
    else:
        iterator=sample(source,[k-offset for k in frames],width)
    for n,rgb in iterator:
        budget(BASE)
        k=n+offset
        rect=gate.rectify(k,rgb)
        data=measure(rect,k,gate.x)
        if k==607:tests=controls(rect,k,gate.x)
        if k in selected:samples.append((rect,data))
        log.append(data)
    folder.mkdir(exist_ok=True,parents=True)
    tag='selector-'+str(width)
    board(samples,folder/(tag+'.png'))
    def first(x):return next((row['frame'] for row in log if row['observed'] and row['observed']>=x),None)
    flags={row['frame']:inspect(row) for row in log if inspect(row)}
    summary=dict(width=width,transform='rectified to 640 x 1320 reference pixels',tap_seconds=TAP,
                 contact_frame=round(TAP*60.),leave_left=first(159),pass_center=first(320.),arrive_right=first(481.),
                 worst_residual=max(abs(row['residual']) for row in log if row['residual'] is not None),
                 minimum_mark_pixels=min(min(row['marks']) for row in log),maximum_elsewhere=max(row['elsewhere'] for row in log),
                 largest_secondary=max(sum(q['area'] for q in row['reflections']) for row in log),inspect=flags)
    print(summary,flush=True)
    (folder/(tag+'.json')).write_text(json.dumps(dict(**summary,controls=tests,frames=log),indent=2),'utf8')
    return summary
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='master-a')
    p.add_argument('--proof',default='audit-master-a')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--checkpoint',action='store_true')
    a=p.parse_args()
    file=(BASE/'parts'/a.name/'shot-00431.mp4') if a.checkpoint else BASE/(a.name+'.mp4')
    run(file,BASE/a.proof,431 if a.checkpoint else 0,a.width)
