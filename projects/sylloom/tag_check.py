"""Layer clearance for both incoming sound assignments.

Use the actual visual functions, including the selected word's corner
strokes and the smallest visible antialiases. Counts are physical 1080p
pixels. The two curved assignment gestures are allowed to reach their
own labels. No other contact is expected.
"""
from link import *
from camera import cv2
from build import emit

class Plate:
    def __init__(self):
        self.x=90
        self.y=92
        w=1740
        h=590
        self.data=np.empty((h,w,4),np.uint8)
        f=sk.ImageInfo.Make(w,h,sk.ColorType.kBGRA_8888_ColorType,sk.AlphaType.kPremul_AlphaType)
        self.s=sk.Surface.MakeRasterDirect(f,self.data,w*4)
        self.c=self.s.getCanvas()
        self.c.translate(-self.x,-self.y)
    def draw(self,fn,*args):
        self.c.clear(sk.ColorTRANSPARENT)
        fn(self.c,*args)
        alpha=cv2.extractChannel(self.data,3)
        mask=cv2.threshold(alpha,1,255,cv2.THRESH_BINARY)[1]
        l,t,w,h=cv2.boundingRect(mask)
        if not w:return None
        return Region(self.x+l,self.y+t,self.x+l+w,self.y+t+h,mask[t:t+h,l:l+w].copy())

class Region:
    def __init__(self,l,t,r,b,mask):
        self.l=l;self.t=t;self.r=r;self.b=b
        self.mask=mask

def space(a,b):
    # A conservative bound first. When the boxes cross, measure from
    # actual alpha coverage on one layer to the closest ink on the other.
    dx=max(a.l-b.r,b.l-a.r)
    dy=max(a.t-b.b,b.t-a.b)
    if max(dx,dy)>0:return float(max(dx,dy))
    x0=min(a.l,b.l)
    x1=max(a.r,b.r)
    y0=min(a.t,b.t)
    y1=max(a.b,b.b)
    plate=np.full((y1-y0,x1-x0),255,np.uint8)
    plate[a.t-y0:a.b-y0,a.l-x0:a.r-x0]-=a.mask
    d=cv2.distanceTransform(plate,cv2.DIST_L2,5)
    crop=d[b.t-y0:b.b-y0,b.l-x0:b.r-x0]
    return float(cv2.minMaxLoc(crop,mask=b.mask)[0])

def audit():
    guard.budget(P,10)
    plate=Plate()
    low={}
    counts={}
    def sample(name,gap,t):
        old=low.get(name)
        if old is None or gap<old['px']:
            low[name]=dict(px=round(float(gap),3),frame=round(float(t),3))
        counts[name]=counts.get(name,0)+1
    def compare(name,a,b,t):
        if a is not None and b is not None:sample(name,space(a,b),t)
    steps=np.arange(468,805,.5)
    for t in steps:
        if t%120==0:guard.budget(P,10)
        w=plate.draw(spoken,t)
        k=plate.draw(source_tag,t,0) if t>=489 else None
        h=plate.draw(source_tag,t,1) if t>=661 else None
        caption=plate.draw(suggestion,t) if 552<t<669 else None
        if w is not None:
            sample('header and words',w.t-HEAD,t)
        if caption:
            case='entry' if t<579 else 'exit' if t>=650 else 'read'
            sample('sentence to score, '+case,TOP-caption.b,t)
            compare('sentence and words',w,caption,t)
        for tag,name in ((k,'Kick'),(h,'Clap')):
            if tag:
                sample(name+' and score',TOP-tag.b,t)
                compare(name+' and words',tag,w,t)
                if caption:compare(name+' and sentence, '+case,tag,caption,t)
        compare('two source labels',k,h,t)
        if 470<=t<=519:
            lead=plate.draw(assignment,t,500,'Kick',0,0)
            compare('Kick line and words',lead,w,t)
        if 640<=t<=691:
            lead=plate.draw(assignment,t,672,'Clap',1,3)
            compare('Clap line and sentence',lead,caption,t)
            compare('Clap line and Kick label',lead,k,t)
            compare('Clap line and words',lead,w,t)
    # From 805 the labels depart together. The capsule uses 89 px either
    # side. Its largest icon/title combination stays within a conservative
    # 116 x 46 half-box. During withdrawal the heads remain on the line,
    # with a 160 px conservative lower extent for the reacting words.
    old=words()
    for t in np.arange(805.,906.,.5):
        phase=u(t,805,824)
        g=u(t,808,828)
        sy=lerp(505,846,phase)
        lower=sy+18*g+46
        top=sy-46
        x1,x2=[lerp(m.computeTightBounds().centerX(),end,phase)
            for m,end in zip(old[:2],[690,1230])]
        sample('exchange label pair',x2-x1-232,t)
        if t<822:sample('exchange labels and score',TOP+493*u(t,805,820)-lower,t)
        extent=[]
        for i,base in enumerate(old[:2]):
            z=base.computeTightBounds()
            lo=lerp(z.centerY(),[446,430][i],phase)
            rb=lo+.5*z.height()*(1+.016*phase) if t<855 else 540+160
            extent.append(rb)
        sample('exchange words and labels',top-max(extent),t)
    clear=all(x['px']>0 for x in low.values())
    report=dict(method='Native ink coverage at half-frame intervals from 468 to 804.5. '
        'Entire visible word, brackets, assignment tags, cue text and wire. A conservative '
        'gap between disjoint boxes, otherwise actual raster separation. Label exit uses '
        'conservative extents at half steps through 905.5. The wire meets its own tag.',
        minimum=low,counts=counts,clear=clear)
    emit(P/'proof'/'tag-clearance.json',report)
    print('tag clearance',low,flush=True)
    assert clear,low
    return report

if __name__=='__main__':audit()
