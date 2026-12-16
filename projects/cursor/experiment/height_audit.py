"""Continuous hero glyph bounding boxes. Film space, units are 1080p pixels."""
from taller import *
from math import hypot
def numbox(group,x,y,size,crop=1e5):
    q=code('-'+group)
    left=x-(len(group)+1.)*.3*size
    base=y-CAP*size
    l,t,r,b=q.ink
    return (left+l*size,base+t*size,left+r*size,min(crop,base+b*size))
def top(f):
    boxes=[]
    if f<1137.:
        s=CHANGE
        x,y=s.locate(CHSIZE,X,CAPY)
        for q in s.words:
            l,t,r,b=q.ink
            boxes.append((x+l*CHSIZE,y+t*CHSIZE,x+r*CHSIZE,y+b*CHSIZE))
    else:
        x,y=TAB.locate(TABSZ,X,CAPY)
        for i,p in enumerate(TAB.words):
            k=ease(f,1134.+i*1.96,1145.+i*2.21,(.3,.005,.23,1.))
            if k<=0.:continue
            u,v=x+(1.-k)*22.,y+(1.-k)*25.
            l,t,r,b=p.ink
            boxes.append((u+l*TABSZ,v+t*TABSZ,u+r*TABSZ,v+b*TABSZ))
    return boxes
def pose(f):
    t=f-AIR_IN
    boxes={}
    for r in (0,1):
        (shown,x,y,size,col),(label,lx,ly,vsize)=position(f,r)
        if r==0 or f<AIR_IN or f>=AIR_OUT:
            crop=1e5
            if r==0 and 0.<=t<=9.:
                crop=CREST+56.
                y+=max(0.,135.+vertical(t,'taller'))
            if r==1 and f>=1130. and f<AIR_IN:
                crop=CREST+56.
                y+=118.*smooth(f,1130.,AIR_IN)
            box=numbox(shown,x,y,size,crop)
            if box[1]<box[-1]:boxes[('target' if r else 'source')]=box
        q=code(label)
        w,h=q.width*vsize,q.whole.h*vsize
        boxes[label]=(lx-w*.5,ly-h*.5,lx+w*.5,ly+h*.5)
    if 0.<=t<35.:
        x=lerp(LEFT,RIGHT,progress(t,0.,35.))
        y=CREST+vertical(t,'taller')
        boxes['in_flight']=numbox('184',x,y,DIG_SIZE)
    return boxes
def spacing(a,b):
    x=max(a[0]-b[2],b[0]-a[2])
    y=max(a[1]-b[3],b[1]-a[3])
    return max(x,y) if max(x,y)<=0. else hypot(max(0.,x),max(0.,y))
def check(scale=20):
    record={}
    def watch(key,value,f):
        if key not in record or value<record[key][0]:
            record[key]=(round(value,3),round(f,4))
    for k in range(1101*scale,1218*scale+1):
        f=k/scale
        items=list(pose(f).items())
        heads=top(f)
        for i,(tag,q) in enumerate(items):
            watch('headline vs '+tag,min(spacing(q,h) for h in heads),f)
            for tag1,p in items[i+1:]:
                watch(' vs '.join(sorted([tag,tag1])),spacing(q,p),f)
    return dict(native_minimum_px_frame=record,step=1/scale,apex_frame=AIR_IN+16.,ground=AIR_OUT,baseline=CREST)

from media import require,digest
import numpy as np
import cv2 as cv
cv.setNumThreads(1)
cv.ocl.setUseOpenCL(False)
import movie
def sample_bounds(f):
    curves={}
    for t in movie.exposure(f):
        for label,(l,u,r,d) in pose(t).items():
            if label in curves:
                a,b,c,e=curves[label]
                l,u,r,d=min(a,l),min(b,u),max(c,r),max(e,d)
            curves[label]=(l,u,r,d)
    return curves
def read_clearance(y,f):
    """Measure ink after AVC in native pixels using the illuminated luma.
    Assign areas to the expected travel envelopes only after including all
    the shutter positions. Search the rest of the lower field for stray ink.
    """
    assert y.shape==(1080,1920)
    # Active code is fully removed at these times. Midway between the 
    # background (45) and the lowest blue-on-dark anti-aliased edges.
    key=cv.compare(y,80,cv.CMP_GT)
    out={}
    out['headline']=cv.boundingRect(key[:407])
    crop=key[407:]
    raw=int(cv.countNonZero(crop))
    counted=0
    for tag,q in sample_bounds(f).items():
        a=max(0,floor(q[0])-4)
        b=max(407,floor(q[1])-4)
        c=min(1920,ceil(q[2])+4)
        d=min(1080,ceil(q[3])+4)
        piece=key[b:d,a:c]
        n=int(cv.countNonZero(piece))
        if not n:
            require(q[3]-q[1]<5.,('missing ink',f,tag,q))
            continue
        tx,ty,w,h=cv.boundingRect(piece)
        out[tag]=(a+tx,b+ty,w,h)
        counted+=n
    pts=[(tag,(x,y,x+w,y+h)) for tag,(x,y,w,h) in out.items()]
    distances={' vs '.join(sorted((tag,name))):round(spacing(a,b),3)
        for i,(tag,a) in enumerate(pts) for name,b in pts[i+1:]}
    return dict(frame=f,positions=out,distances=distances,bright=raw,beyond=raw-counted)
def read_value(raw,f,converter):
    # Exclude the minus and the caret. Read the actual three glyph interiors.
    a=converter(raw,134,60,1212,694,134,60)[:,:,::-1]
    strength=a.mean(axis=-1)
    bright=np.percentile(strength,94)
    mask=strength>=bright
    rgb=np.round(np.median(a[mask],axis=0),2)
    return dict(frame=f,interior_rgb=rgb.tolist(),red_minus_blue=float(rgb[0]-rgb[2]))
def result(samples,colors,folder):
    require([a['frame'] for a in samples]==list(range(1109,1208)),'pair samples missing')
    require([c['frame'] for c in colors]==[1213,1223,1224,1249],'value samples missing')
    observed={}
    for row in samples:
        for name,val in row['distances'].items():
            if name not in observed or val<observed[name][0]:
                observed[name]=[val,row['frame']]
    peak=max(abs(r['beyond']) for r in samples)
    print(pulse(),'actual brightness bounds',observed,'outside travel area',peak,flush=True)
    prior=check(scale=100)
    report=dict(geometry=prior,observed=observed,cutoff_y=80,
                outside_covered_area_worst=peak,native_color=colors,steps=samples)
    save(folder/'height-audit.json',report)
    for k,v in prior['native_minimum_px_frame'].items():
        require(v[0]>25.,('motion envelopes',k,v))
    for k,v in observed.items():
        require(v[0]>19.,('decoded legibility',k,v))
    require(peak<=5,('unexpected ink',peak))
    for row in colors:
        if row['frame']>=1224:require(row['red_minus_blue']>55.,('accepted ink',row))
        else:require(row['red_minus_blue']<0.,('ghost ink',row))
    return {k:v for k,v in report.items() if k!='steps'}

