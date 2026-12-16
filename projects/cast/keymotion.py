"""The active Keyword field and the action that submits the form.
The small vertical marks belong to the actual in-app controls.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


from ray import *


FIELD_H=32
SCALE={
    "real":(266.18,662,4.52),
    "balance":(113.68,662,5.51),
    "near":(389,698,6.51),
    "tight":(682,739,8.15),
    "spot":(583,721,7.19),
    "anchor":(630,714,7.16),
}


def framing(style):
    left,axis,k=SCALE[style]
    if style=="anchor":
        from editor import slogan
        left=slogan(1394).part("three-letter").box[0]
    return Place(left-387*k,axis-276*k,k)


def count_word(c,t):
    from editor import slogan
    p=spine(t,1358,1393,.53)
    q=slogan(t).moved(0,164*p)
    q.part("with a").draw(c)
    q.part("keyword.").draw(c)
    middle=q.part("three-letter")
    if t<1417:return middle.draw(c,RED)
    count=sum(spine(t,j,j+7.82,.38,1.58,2.52) for j in (1417,1427,1437))
    if count>=2.999:return middle.draw(c)
    l,u,r,d=middle.box
    w=(d-u)*.46
    mark=mix(l-w,r+w,count/3)
    middle.draw(c,RED)
    c.save()
    facet(c,-3000,mark,.72,middle.center[1])
    middle.draw(c)
    c.restore()


def pulse(c,t):
    from editor import slogan
    p=spine(t,1358,1393,.53)
    q=slogan(t).moved(0,164*p)
    q.part("with a").draw(c)
    q.part("keyword.").draw(c)
    middle=q.part("three-letter")
    if t<1413:return middle.draw(c,RED)
    if t>=1455:return middle.draw(c)
    l,u,r,d=middle.box
    w=(d-u)*1.71
    energy=sum(math.exp(-((t-j)/4.3)**2) for j in (1417,1427,1437))
    amount=smooth(t,1434,1455)
    body=color(RED,WHITE,amount)
    bright=color(body,0xFFEBE8,energy*.64)
    x=mix(l-w,r+w,phase(t,1411,1443))
    y=(u+d)/2
    sw=w/(1+.70*.70)
    face=linear((x-sw,y+.7*sw),(x+sw,y-.7*sw),[(0,body),(.5,bright),(1,body)])
    middle.draw(c,paint=face)


def caption(c,t,field,l,y):
    # The label remains at the correct left margin during contraction.
    s=spine(t,1447,1463,.42,2.32,2.31)
    if s>=1:return
    q=field.type(ui_run("Keyword",11.45,387.74,239))
    c.save()
    clip(c,l-7,406,1643,550)
    q.draw(c,WHITE,.61*(1-s*s),dx=l-field.point(387,0)[0],dy=-157*s)
    c.restore()


def controls(c,p,offset=0):
    p.enter(c)
    c.translate(0,offset)
    ui(c,"Save Snippet",12.23,611.79,449,WHITE,UI_TEXT)
    key(c,703,449,"cmd")
    key(c,723,449,"return")
    c.restore()


def keys(c,t,field,l,cy,weight=1):
    k=field.k
    x=l+12*k
    q=origin("ggg",13.79*k,x,cy+5.10*k,UI_TEXT)
    q.draw(c,WHITE,weight)
    caret(c,q.end+1.17*k,cy,13.9*k,1.47*k,(1-smooth(t,1449,1456))*weight)


def geometry(field,p):
    from editor import BUTTON
    l,cy=field.point(387,276)
    w=mix(field.k*307,144*BUTTON.k,p)
    h=mix(field.k*32,35*BUTTON.k,p)
    l=mix(l,960-72*BUTTON.k,p)
    cy=mix(cy,662,p)
    radius=mix(field.k*11.5,BUTTON.k*17.5,p)
    return l,cy,w,h,radius


def ring(c,p,field,l,cy,w,h,r,fill=-1,rim=-1):
    from editor import BUTTON
    if fill<0:fill=.058-.028*p
    if rim<0:rim=.93-.8*p
    sw=mix(field.k,BUTTON.k*.87,p)
    step=sw*.5*(1-p)
    rect(c,l,cy-h/2,l+w,cy+h/2,ink(WHITE,fill),r)
    rect(c,l+step,cy-h/2+step,l+w-step,cy+h/2-step,
         ink(WHITE,rim,sw),r-.3*field.k*(1-p))


def wipe(c,t,field):
    # The live field contracts around its letters. The submitted action is
    # already there when the edge passes. The g characters leave last.
    from editor import BUTTON
    p=spine(t,1445,1476,.48,2.74,2.8)
    l,cy,w,h,r=geometry(field,p)
    caption(c,t,field,l,cy)
    ring(c,p,field,l,cy,w,h,r)
    track=spine(t,1452,1468,.493,2.41,2.32)
    boundary=mix(1565,387,track)
    c.save()
    clip(c,l+5,cy-h/2+5,l+w-5,cy+h/2-5,r-5)
    c.save()
    facet(c,-2700,boundary,.53,cy)
    keys(c,t,field,l,cy)
    c.restore()
    if track>0:
        c.save()
        facet(c,boundary+2,3000,.53,cy)
        controls(c,BUTTON)
        c.restore()
    c.restore()


def turn(c,t,field):
    from editor import BUTTON
    p=spine(t,1445,1476,.48,2.21,2.6)
    l,cy,w,h,r=geometry(field,p)
    caption(c,t,field,l,cy)
    k=spine(t,1450,1471,.494,1.61,1.74)
    ca=math.cos(PI*k)
    linekey=math.sin(PI*k)
    if abs(ca)<.012:
        line(c,l,cy,l+w,cy,WHITE,3,.54)
        return
    c.save()
    c.translate(0,cy)
    c.skew(.086*linekey,0)
    c.scale(1,abs(ca))
    c.translate(0,-cy)
    z=1 if ca<0 else 0
    fill=.058-.028*p+.085*linekey
    rim=.93*(1-z)+.13*z
    ring(c,p,field,l,cy,w,h,r,fill,rim)
    if ca>0:keys(c,t,field,l,cy)
    else:
        c.translate(0,cy-662)
        controls(c,BUTTON)
    c.restore()


def fold(c,t,field):
    # A thin control pivots on the same baseline as the action behind it.
    from editor import BUTTON
    p=spine(t,1445,1476,.48,2.38,2.38)
    l,cy,w,h,r=geometry(field,p)
    caption(c,t,field,l,cy)
    k=spine(t,1450,1471,.494,1.61,1.74)
    ca=math.cos(PI*k)
    si=math.sin(PI*k)
    if abs(ca)<.012:
        line(c,l,cy,l+w,cy,WHITE,2.3,.57)
        return
    c.save()
    cx=l+w/2
    # Perspective about the line of text, in native coordinates.
    s=si if ca>0 else -si
    c.translate(cx,cy)
    c.concat(skia.Matrix.MakeAll(1,.052*s,0,0,abs(ca),0,0,-s/2130.,1))
    c.translate(-cx,-cy)
    rim=.93 if ca>0 else .13
    fill=.058-.028*p+.039*si
    ring(c,p,field,l,cy,w,h,r,fill,rim)
    if si>.08:
        # A subdued reflection is attached to the rotating surface.
        travel=math.sin((k-.5)*PI)
        low=cy-h/2
        high=cy+h/2
        z=si**1.5
        a=.043*z*(.6+.4*travel)
        b=.056*z*(.6-.4*travel)
        rect(c,l,low,l+w,high,linear((0,low),(0,high),
                   [(0,WHITE,a),(.54,WHITE,.012*z),(1,WHITE,b)]),r)
    if ca>0:keys(c,t,field,l,cy)
    else:
        c.translate(cx-960,cy-662)
        controls(c,BUTTON)
    c.restore()


def keys_in(c,t,move,value,method):
    from editor import FORM,field_only,shift,announced
    style,entry=method.split("-")
    field=framing(style)
    if t<1445:
        field_only(c,FORM.between(field,move),value)
    elif t>=1476:shift(c,t)
    elif entry=="turn":turn(c,t,field)
    elif entry=="wipe":wipe(c,t,field)
    elif entry=="fold":fold(c,t,field)
    else:raise ValueError(method)
    if t<1487:
        fn=pulse if entry=='fold' else count_word
        fn(c,t)
    else:announced(c,t,"C")


def compare(c,t,mode):
    from editor import assignment
    assignment(c,t,mode)


if __name__=="__main__":
    from proofplates import compact
    if len(sys.argv)>1:
        compact("click",["balance-fold","near-fold","anchor-fold"],
                [1371,1388,1411,1419,1428,1437,1441,1451],compare,(0,0,W,H),226)
        compact("return",["balance-fold","near-fold","anchor-fold","anchor-turn"],
                [1455,1458,1460,1462,1464,1468],compare,(0,301,W,1001),274,focus=[1458,1462])
        raise SystemExit
    compact("fingers",["C","balance-wipe","near-wipe","tight-wipe","spot-wipe"],
            [1375,1394,1419,1437,1449],compare,(0,0,W,H),294,focus=[1437])
    compact("commit",["C","balance-wipe","near-wipe","near-turn"],
            [1452,1457,1459,1461,1464,1468],compare,(0,331,W,924),278,focus=[1461])
