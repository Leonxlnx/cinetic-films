"""Continuous hero glyph bounding boxes. Film space, units are 1080p pixels."""
from up import *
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
    return dict(native_minimum_px_frame=record,step=1/scale,apex_frame=AIR_IN+16.,ground=AIR_OUT,hold=CREST)
if __name__=="__main__":
    print(json.dumps(check(),indent=2))
