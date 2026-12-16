"""Carry one sentence from its display master to the original UI master.

A jump between the two static weight instances displaces the end of the
string about ten pixels. Here every quadratic in the actual source font
keeps its own anchor, tangent, accent attachment and kerning movement.
"""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
from vector import *

def quadratic(path,points,flags,x,y):
    # Recover all explicit and implied TrueType points. In particular,
    # keep the collinear ones that Skia may discard at just one weight.
    pts=[(x+p[0],y-p[1]) for p in points]
    active=[bool(f&1) for f in flags]
    if not pts:return
    def middle(a,b):
        return ((a[0]+b[0])*.5,(a[1]+b[1])*.5)
    if active[0]:
        start=pts[0]
        pts=pts[1:];active=active[1:]
    elif active[-1]:
        start=pts[-1]
        pts=pts[:-1];active=active[:-1]
    else:start=middle(pts[-1],pts[0])
    path.moveTo(*start)
    last=None
    for p,on in zip(pts,active):
        if on:
            if last is None:path.lineTo(*p)
            else:path.quadTo(*last,*p)
            last=None
        else:
            if last is not None:path.quadTo(*last,*middle(last,p))
            last=p
    if last is not None:path.quadTo(*last,*start)
    path.close()

def paths(s,weight,tracking):
    from fontTools.ttLib import TTFont
    font,_,em=fonts(weight)
    q=hb.Buffer()
    q.add_str(s);q.guess_segment_properties()
    hb.shape(font,q,{'kern':True,'liga':True,'tnum':False})
    p=sk.Path()
    pos=0.
    with TTFont(D/'assets'/f'g{weight}.ttf') as source:
        glyf=source['glyf']
        for info,loc in zip(q.glyph_infos,q.glyph_positions):
            name=source.getGlyphName(info.codepoint)
            pt,ends,flags=glyf[name].getCoordinates(glyf)
            first=0
            for last in ends:
                seq=slice(first,last+1)
                quadratic(p,pt[seq],flags[seq],pos+loc.x_offset,-loc.y_offset)
                first=last+1
            pos+=loc.x_advance+tracking*em
    return p,pos/em-tracking,em

@cache(4)
def pair(s):
    head,w0,em=paths(s,450,-.035)
    tail,w1,other=paths(s,400,-.014)
    if em!=other or not head.isInterpolatable(tail):
        raise ValueError('The Geist masters must have matching source topology')
    return head,tail,em,w0,w1

def phrase(c,s,x,y,z,u,ink):
    head,tail,em,_,_=pair(s)
    if u<.00001:p=head
    elif u>.99999:p=tail
    else:
        p=sk.Path()
        if not head.interpolate(tail,1.-u,p):raise ValueError(s)
    with move(c,x,y+.346*z,z/em):c.drawPath(p,pen(ink))

def study():
    from interface import PROMPT
    import cv2 as cv
    cv.setNumThreads(1)
    head,tail,em,w0,w1=pair(PROMPT)
    print(head.countPoints(),tail.countPoints(),'em',em,'advance',w0,w1)
    for k,j,b,t in ((0,head,450,-.035),(1,tail,400,-.014)):
        plots=[]
        for trial in range(2):
            s=sk.Surface(2944,236)
            c=s.getCanvas();c.clear(color(WHITE))
            if trial:label(c,PROMPT,23.,117.,169.,BLACK,b,t,0)
            else:phrase(c,PROMPT,23.,117.,169.,k,BLACK)
            plots.append(s.makeImageSnapshot().toarray()[:,:,0])
        diff=cv.absdiff(*plots)
        print(k,'mean',float(diff.mean()),'max',diff.max(),'pixels over 80',np.sum(diff>80))
        assert diff.mean()<.65
    s=sk.Surface(1664,550)
    c=s.getCanvas();c.clear(color(WHITE))
    for k in range(5):phrase(c,PROMPT,52.,62.+108.*k,92.,k/4.,BLACK)
    cv.imwrite(str(D/'review'/'leading.png'),s.makeImageSnapshot().toarray())

if __name__=='__main__':study()
