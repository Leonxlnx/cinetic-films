"""The active dissection. Two framings of the same four conserved triangles."""
from ledger import *
from clockwork import *
def shape_size(k):
    return [(.745,.991),(.866,1.)][k==4]
def number(c,which,h,x,y,ton=BLACK):
    q=four() if which==4 else textshape(str(which),'Heavy',-.015)
    text(c,q,x,y,h,ton,ax=.5,ay=.5)
def power(c,which,x,y,h,ton=BLACK):
    q=four() if which==4 else textshape(str(which),'Heavy',-.015)
    x0,y0,w0,h0=boxshape(q)
    w=h*w0/h0
    exp=h*.381
    x+=.5*(w+.045*h+.62*exp)
    text(c,q,x-.045*h-.62*exp,y,h,ton,ax=1.,ay=.5)
    text(c,'2',x,y-h*.52,exp,ton,'Strong',-.015,1.,.0)
def equation(c,t,ton=BLACK):
    p=arrival(t,-.16,.135)
    q=arrival(t,.13,.525)
    a=ease(t,.872,1.399,2.38)
    b=ease(t,1.009,1.526,2.28)
    h=292.
    power(c,3,226.,539.+770.*(1.-p)-863.*a,h,ton)
    power(c,4,753.,539.+770.*(1.-q)+835.*b,h,ton)

@lru_cache(None)
def stop(word,x,h,ls):
    # Measure the actual final letter of the complete line. Inter gives
    # this period a round, square-bounded ink box at the common baseline.
    p=textshape(word+'.','Strong',ls)
    _,top,width,height=boxshape(p)
    _,y,a,b=boxshape(textshape('.','Strong',ls))
    k=h/height
    return x+(width-.5*a)*k,534.+(y-top+.5*b)*k,b*k
PIECES=stop('pieces',80.,190.,-.023)
AREA=stop('area',76.,188.,-.025)
def change(t):return ease(t,3.901,4.797,1.7)
def leave_word(t):return ease(t,5.51,6.206,2.21)
def punctuation(t):
    if t<3.901:
        return hermite(t,[
            (1.115,472.,539.,30.),(1.333,558.,572.,34.),
            (1.538,699.,632.,36.),(1.708,*PIECES)])
    z=change(t)
    p=ramp(z,.183,.82)
    x=mix(PIECES[0]+80.*z,AREA[0]-82.*(1.-z),p)
    y=mix(PIECES[1]-65.*z,AREA[1]+74.*(1.-z),p)
    return x-1003.*leave_word(t),y,mix(PIECES[2],AREA[2],p)
@lru_cache(None)
def stop_arcs():
    # Inter's period comprises eight quadratic arcs starting at the
    # lowest point. The four corners of each arm share those curves.
    p=fitted('.',0.,0.,h=2.,k='Strong',ls=-.023,ax=.5,ay=.5)
    if p.getVerbs()!=[sk.Path.kMove_Verb]+[sk.Path.kQuad_Verb]*8+[sk.Path.kClose_Verb]:
        raise ValueError('Unexpected period outline.')
    return tuple((q.x(),q.y()) for q in p.getPoints(p.countPoints()))
def arm(p,w,h,r):
    if r<1.e-6:
        p.addRect(rect(-w,-h,2*w,2*h))
        return
    arcs=stop_arcs()
    for j,(sx,sy) in enumerate([(-1,1),(-1,-1),(1,-1),(1,1)]):
        x=(w-r)*sx;y=(h-r)*sy
        def at(i):
            u,v=arcs[4*j+i]
            return x+u*r,y+v*r
        if j==0:p.moveTo(*at(0))
        else:p.lineTo(*at(0))
        p.quadTo(*at(1),*at(2))
        p.quadTo(*at(3),*at(4))
    p.close()
def join(c,t,ton):
    # Never rotate one operation into another. As the powers leave, the
    # four arms of + retract and its centre becomes a single moving period.
    rise=arrival(t,.27,.54)
    if rise<=.00001:return
    fold=ease(t,1.076,1.327,1.635)
    x,y,h=punctuation(t)
    if fold>=1.:
        text(c,'.',x,y,h,ton,'Strong',-.023,.5,.5)
        return
    xf(c,x,y,rise)
    h*=.5
    w=mix(66.,h,fold)
    r=h*ramp(fold,.55,1.)
    # Draw once so the edges never accumulate two layers of coverage
    # just before the arms become the printed full stop.
    path=sk.Path()
    arm(path,w,h,r)
    arm(path,h,w,r)
    c.drawPath(path,paint(ton))
    c.restore()
def comment(c,t,ton=BLACK):
    leave=leave_word(t)
    words=[('Same',164.,309.,'Display',1.215,1.709),('pieces',190.,534.,'Strong',1.353,1.93)]
    for j,(s,h,y,k,lo,hi) in enumerate(words):
        q=fitted(s,80.,y,h=h,k=k,ls=-.023)
        intro=arrival(t,lo,hi,3.8)
        if j==0:
            rectclip(c,32.,292.,906.,206.)
            translated(c,q,-1003.*leave,211.*(1.-intro),paint(ton))
            c.restore()
            continue
        if t<3.86:
            rectclip(c,32.,517.,906.,269.)
            translated(c,q,-1003.*leave,288.*(1.-intro),paint(ton))
            c.restore()
        else:
            p=fitted('area',76.,534.,h=188.,k='Strong',ls=-.025)
            # Exchange the two nouns across the same slant as the travelling
            # hypotenuse. The persistent first line never changes baseline.
            tx=change(t)
            xf(c,-1003.*leave,0.)
            bound=1490.-2220.*tx
            gap=226.*sin(tx*pi)
            mask=polygon([(-150.,-300.),(2400.,-300.),(2400.,bound+1800.-gap),(-150.,bound-112.5-gap)])
            setclip(c,mask)
            translated(c,q,80.*tx,-65.*tx,paint(ton))
            c.restore()
            c.save()
            c.clipPath(transform(mask,0.,2.*gap),sk.ClipOp.kDifference,True)
            translated(c,p,-82.*(1.-tx),74.*(1.-tx),paint(ton))
            c.restore();c.restore()
def lateral(c,t,ton=BLACK):
    a=arrival(t,-.13,.124)
    b=arrival(t,.116,.52)
    p=ease(t,2.322,SHORT,1.9)
    q=ease(t,2.615,LONG,2.4)
    power(c,3,246.,737.-478.*a-788.*p,354.,ton)
    power(c,4,1670.+688.*q,227.+564.*b,359.,ton)
def timing(t):
    a=ease(t,2.293,SHORT,1.87)
    b=ease(t,2.624,LONG,1.897)
    z=ease(t,3.672,SLIDE,1.802)
    speed=max(4*a*(1-a),4*b*(1-b),4*z*(1-z))
    return a,b,z,speed
def point(t,design=0):
    # The outer square remains a physical frame while its contents move.
    # Only the camera changes distance.
    if not design:
        keys=[(-.3,1439.,534.,111.,.0),(.31,1412.,539.,123.,.0),(1.41,1412.,540.,123.,.0),
              (2.151,1412.,540.,124.,.0),(3.59,1412.,540.,126.,.0),(4.79,1412.,540.,126.,.0),
              (5.461,1412.,540.,126.,.0),(5.812,1276.,530.,136.,-3.1),(6.441,960.,540.,188.,-STEP_ANGLE)]
    else:
        keys=[(-.3,960.,540.,112.,.0),(.61,960.,540.,130.,.0),(1.832,960.,540.,128.,.0),
              (2.342,961.,540.,129.,.0),(3.107,1018.,567.,154.,-2.67),
              (3.576,928.,516.,178.,4.46),(3.896,955.,540.,147.,1.16),
              (4.791,960.,540.,133.,.0),(5.482,960.,540.,136.,.0),
              (6.256,960.,540.,188.,-STEP_ANGLE)]
    return hermite(t,keys)
def rows(c,t,ink=BLACK):
    u=188.;size=5*u
    glyph=fitted('25',0.,0.,h=size*.451,k='Heavy',ls=-.009,ax=.5,ay=.5)
    answer=fitted('5',0.,0.,h=size*.789,k='Heavy',ls=.0,ax=.5,ay=.5)
    xf(c,960.,540.)
    for j in range(5):
        d=ease(t,6.52+.079*j,6.87+.081*j,1.87)
        rectclip(c,-size*.5,(j-2.5)*u,size,u)
        translated(c,glyph,-size*d,0.,paint(ink))
        translated(c,answer,size*(1.-d),0.,paint(ink))
        c.restore()
    c.restore()
def turn(c,t,design=0):
    reverse=design==1
    paper,ink=((PITCH,WHITE) if reverse else (PAPER,BLACK))
    c.clear(color(paper))
    if not reverse:
        if t<1.53:equation(c,t,ink)
        if 1.18<t<6.228:comment(c,t,ink)
        if t<6.228:join(c,t,ink)
    else:lateral(c,t,ink)
    x,y,u,theta=point(t,design)
    a,b,z,speed=timing(t)
    xf(c,x,y,1.,theta)
    c.translate(-3.5*u,-3.5*u)
    register(c,u,a,b,z,t*1.263,speed,design,1.-ramp(t,3.36,3.75),float(t<6.48),1.)
    c.restore()
    if t>=6.48:rows(c,t,ink)
if __name__=='__main__':
    folder=S/'turn-a';folder.mkdir(exist_ok=True)
    for k in range(2):
        for j,t in enumerate((.63,1.224,2.36,2.91,3.248,3.583,4.1,4.28,4.55,4.98,5.88,6.12,6.52,6.87,7.23)):
            s,c=sheet(640)
            turn(c,t,k)
            encode(folder/f'{k}-{j}.png',pixels(s))
