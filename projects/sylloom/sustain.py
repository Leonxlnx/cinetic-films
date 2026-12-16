"""Extend a lowercase e along six real horizontal tangencies.

Four of its arcs lie flat for an instant. Its crossbar contributes two
straight edges. The stroke ends and the round counters keep their exact
Onest drawing. A short amount of new curve lies between those points.
"""
from sentence import *

@lru_cache(maxsize=1)
def message():
    return phrase('Let the next one linger.',117,471,-.036)

@lru_cache(maxsize=1)
def structure():
    sentence=message()
    full=sentence.L
    index=full.text.rfind('e')
    start=full.text.index('linger')
    letter=full.slice(index,index+1)
    left=full.slice(start,index)
    right=full.slice(index+1,len(full.text)-1)
    dot=full.slice(len(full.text)-1)
    return letter,left,right,dot

def draw_e(amount,back):
    shape=structure()[0]
    if amount<.001:return shape
    l,t,r,b=box(shape)
    x0=(l+r)/2
    y0=(t+b)/2
    out=sk.Path()
    first=last=None
    links=0
    def side(x):return -1 if x<x0 else 1
    def pos(q,d):
        return q.x()+amount*.5*d,q.y()
    def bridge(x,y,a):
        nonlocal links
        sign=-a
        left=x+a*amount*.5
        full=sign*amount
        k=0 if y<y0-12 else 1 if y<y0+12 else 2
        rise=back[k]
        out.cubicTo(left+full*.24,y,left+full*.24,y+rise,x,y+rise)
        out.cubicTo(left+full*.76,y+rise,left+full*.76,y,left+full,y)
        links+=1
    for verb,z in shape:
        if verb==sk.Path.kMove_Verb:
            first=last=None
            origin=z[0]
            continue
        if verb==sk.Path.kClose_Verb:
            if first!=last:
                assert abs(origin.x()-x0)<2
                bridge(origin.x(),origin.y(),last)
            out.close()
            continue
        if verb==sk.Path.kLine_Verb:
            a,d=side(z[0].x()),side(z[1].x())
        elif verb==sk.Path.kQuad_Verb:
            mid=(z[0].x()+2*z[1].x()+z[2].x())*.25
            a=d=side(mid)
        else:raise ValueError(verb)
        if first is None:
            out.moveTo(*pos(z[0],a))
            first=a
        elif a!=last:
            assert abs(z[0].x()-x0)<2
            bridge(z[0].x(),z[0].y(),last)
        if verb==sk.Path.kLine_Verb:
            if a!=d:
                assert abs(z[1].y()-z[0].y())<.005
                out.lineTo(x0+.5*a*amount,z[0].y())
                bridge(x0,z[0].y(),a)
            out.lineTo(*pos(z[1],d))
        else:
            out.quadTo(*pos(z[1],d),*pos(z[2],d))
        last=d
    assert links==6,links
    return out

def handle(t):return u(t,1302,1335)

def pose(t,travel=None):
    if travel is None:
        travel=structure()[0].computeTightBounds().width()
    amount=travel*handle(t)*(1-u(t,1342,1355))
    # The three strokes answer in sequence but have a shared landing.
    back=[]
    for j in range(3):
        q=beat(t,1320+3*j,12,15-3*j)
        m=beat(t,1341+j,6+j,11)
        back.append(.097*amount*(-q+.42*m))
    return amount,back

def render(c,t,travel=None):
    sentence=message()
    letter,left,right,dot=structure()
    amount,back=pose(t,travel)
    for word in sentence.am[:-1]:
        paint(c,tx(word.path,-.5*amount),INK)
    before=tx(left,-.5*amount)
    after=tx(right,.5*amount)
    paint(c,before,INK)
    paint(c,after,INK)
    paint(c,tx(dot,.5*amount),INK)
    loop=draw_e(amount,back)
    strength=plateau(t,1305,1323,1340,1353)
    paint(c,loop,blend(INK,PURPLE,strength))
    l,v,r,y=box(sentence.am[-1].path)
    reach=beat(t,1335,32,21)
    # End the underline before the stop. One physical stroke keeps time
    # with the handle as it extends from one to two beats.
    l-=.5*amount
    end=lerp(l,after.computeTightBounds().right(),reach)
    segment(c,l,y+17,end,y+17,PURPLE,5,reach)

def samples(c):
    wash(c,PAPER)
    for j,dist in enumerate([32,52,71,101]):
        ph=message()
        y=124+253*j
        with local(c,*ph.origin(x=960,y=y)):render(c,1329,dist)

if __name__=='__main__':still(samples,'duration-options.png',.74)
