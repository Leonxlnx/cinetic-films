"""An interlocked S. The signature is a single measured set of visible contours."""
from stage import *

def stroke(p,width):
    q=sk.Path()
    b=ink(INK,Style=sk.Paint.kStroke_Style,StrokeWidth=width)
    b.setStrokeCap(sk.Paint.kRound_Cap); b.setStrokeJoin(sk.Paint.kRound_Join)
    b.getFillPath(p,q)
    return q

def slices(p,x0,x1,y0=-400,y1=400):
    return meet(p,square(x0,y0,x1,y1))

def halfturn(path):
    return tx(path,100,100,-1,-1)

def hook(y=57,w=22,r=20):
    # Flat terminals are beveled at a different phase on each half.
    c=curve((91,11),(36,11),(19,11,11,20,11,34),(11,48,20,y,36,y),(68,y))
    return stroke(c,w)

@lru_cache(maxsize=24)
def emblem(k=0):
    if k in [8,9]:
        # A compact 100-unit, two-voice mark. The ½-beat cut is a
        # constant 1:2 slope mirrored in the two ascenders.
        r=20
        bsp=20*.55228474983
        rail=curve((90,10),(30,10),(30-bsp,10,10,30-bsp,10,30),(10,30+bsp,30-bsp,50,30,50),(71,50))
        w=stroke(rail,20)
        t=47.6 if k==8 else 50.4
        clip=curve((t-7,64),(t+7,36),(110,36),(110,64),None)
        w=cut(w,clip)
        return w,halfturn(w)
    if k==0 or k==1:
        p=hook(54,22)
        p=cut(p,curve((36,71),(53,30),(130,30),(130,71),None))
        if k==1: p=cut(p,curve((29,67),(40,43),(48,43),(37,67),None))
        return p,halfturn(p)
    if k in [2,3]:
        a=curve((6,87),(28,87),(60,87,40,13,72,13),(94,13))
        b=curve((94,87),(72,87),(40,87,60,13,28,13),(6,13))
        x=stroke(a,23)
        y=cut(stroke(b,23),stroke(a,35))
        if k==3:
            return tx(x,0,0,1,1),y
        def rot(p):
            d=sk.Path();p.transform(sk.Matrix.MakeAll(0,1,0,1,0,0,0,0,1),d);return d
        return rot(x),rot(y)
    if k==4:
        outer=curve((89,12),(37,12),(5,12,5,50,37,50),(63,50),(95,50,95,88,63,88),(11,88))
        p=stroke(outer,20)
        star=curve((36,61),(45,39),(72,39),(63,61),None)
        return cut(slices(p,-10,50),star),cut(slices(p,50,103),star)
    if k in [5,6,7]:
        d=5 if k==6 else 0
        # The next shuttle is the negative of the last. Each stroke
        # retreats to make a bridge that takes the other's weight.
        p=hook(50,22)
        p=cut(p,curve((51-d,64),(64-d,36),(130,36),(130,64),None))
        if k==7:
            p=cut(p,curve((27,66),(38,42),(43,42),(32,66),None))
        return p,halfturn(p)
    raise ValueError(k)

@lru_cache(maxsize=12)
def brandletters(k=0):
    l=shape('Sylloom',131,536,-.052)
    if k==0:return l.full
    # Custom cuts for the two tall letters, preserving the original x-height.
    path=l.slice(0,2)
    for it in l.parts[2:4]:
        x,y,r,b=box(it.path)
        w=r-x
        h=6 if k==1 else 11
        path.addPath(curve((x,y+h),(r,y),(r,b-h),(x,b),None))
    path.addPath(l.slice(4))
    return path

@lru_cache(maxsize=80)
def badge(k=8,style=1):
    p,q=emblem(k)
    b=join(p,q).computeTightBounds()
    s=98/b.height()
    p=tx(p,-b.left()*s,-b.top()*s,s)
    q=tx(q,-b.left()*s,-b.top()*s,s)
    v=brandletters(style)
    vb=v.computeTightBounds()
    word=tx(v,b.width()*s+25-vb.left(),1-vb.top())
    item=sk.Path()
    item.addPath(p);item.addPath(q);item.addPath(word)
    rect=item.computeTightBounds()
    return tuple(tx(g,-rect.centerX(),-rect.centerY())for g in (p,q,word))

def signature(c,x,y,size,scheme=0,k=8,style=1):
    col=[(LILAC,YOLK,SNOW),(PURPLE,INK,INK),(PURPLE,MULBERRY,INK),(BUTTER,LILAC,SNOW)][scheme]
    with local(c,x,y,size/131):
        for p,a in zip(badge(k,style),col):paint(c,p,a)

def board(c):
    for i,k in enumerate([8,8,9,9,8,9,8,9]):
        ax=i%2; y=(i//2)*280
        bg=INK if ax==1 else PAPER
        if i>=4:bg=(LILAC,YOLK,INK,INK)[i-4]
        rect(c,ax*870,y,ax*870+870,y+280,bg)
        scheme=(1,0,1,0,1,1,3,3)[i]
        signature(c,ax*870+435,y+110,141,scheme,k,1)
        signature(c,ax*870+435,y+220,48,scheme,k,1)
if __name__=='__main__':still(board,'signatures.png',1,1740,1120)
