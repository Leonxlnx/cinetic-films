"""The leading dot of the conversation comes from the hypotenuse."""
from ledger import *
from clockwork import *
DOT_Q=(-1.082,40.861)
RADIUS=10.639
DOT_X=267.+.6*DOT_Q[0]+.8*DOT_Q[1]
DOT_Y=343.-.8*DOT_Q[0]+.6*DOT_Q[1]
LEVEL=(*four_xy(DOT_X,DOT_Y),FOUR_SCALE,0.,0.)
UI_CUT=3.40
ENTRANCE=(831.,539.,12.30)
def lens(t):
    # Every sample is expressed about the centre of the released dot.
    # At the edge the glyph recedes on one side while the dot inverts.
    x,y,k=LEVEL[:3]
    return hermite(t,[
        (-.017,1116.,802.,7.14,41.,0.),
        (.169,1161.,681.,4.18,26.8,0.),
        (.515,x+39.*k,y-.82*k,1.157*k,1.87,0.),
        (.788,x+13.*k,y-7.5*k,1.025*k,0.,0.),
        (.978,*LEVEL),
        (2.221,*LEVEL),
        (2.451,x-24.*k,y+29.*k,1.176*k,.0,.0),
        (2.749,1005.,503.,2.375,.0,7.6),
        (2.976,937.,544.,5.322,.0,47.73),
        (3.17,899.,555.,15.867,.0,119.71),
        (UI_CUT,831.,539.,22.84,.0,156.)])
def travel(c,t,sheet=0):
    x,y,k,theta,v=lens(t)
    a=DOT_X+v*.8
    b=DOT_Y+v*.6
    frame(c,x,y,k,(a,b),theta)
@lru_cache(120)
def channel(d):
    return polygon([(525.+d,640.+d),(165.-2.*d,640.+d),(525.+d,160.-3.*d)])
def facets(c,t,design=0,mask=None,strength=1.):
    if mask is None:mask=four()
    setclip(c,mask)
    glow=1.-ramp(t,.514,1.367)
    speed=ease(t,-.163,.923,1.53)
    load=ramp(t,2.214,2.73)
    sweep=125.-260.*step(t,2.59,3.407)
    float_band=184.-224.*ramp(t,.98,2.77)
    if design!=2:
        for i in range(24):
            d=(i+.5)*7.5
            shadow=exp(-((d-84.+127.*speed)*.038)**2)
            band=exp(-((d+26.-244.*speed)*.021)**2)*glow
            wave=exp(-((d-36.+80.*speed)*.015)**2)*glow
            spot=exp(-((d-sweep)*.044)**2)*load
            main=(.007+.035*shadow+.096*band+.07*wave+.19*spot)
            main+=.032*exp(-((d-float_band)*.034)**2)
            if design==1:main*=1.8
            f=channel(d)
            c.drawPath(f,stroke(None,WHITE,main*strength,5.9))
            c.drawPath(channel(d-1.6),stroke(None,WHITE,(.035*glow+.17*band+.16*spot)*strength,.74))
            c.drawPath(channel(d+1.6),stroke(None,PITCH,(.43*glow+.61*spot)*strength,1.74))
    c.restore()
def ledger(c,t):
    # The cuts of the grid are a fraction of the counter width.
    # The inner white turns into that of the composer at the crossing.
    plate=polygon(COUNTER)
    setclip(c,plate)
    c.drawPath(plate,paint(tint(PAPER,WHITE,ramp(t,3.044,3.351))))
    for j in range(1,4):
        for axis in (0,1):
            vi=j>0 and axis==0
            u=525.-120*j if vi else 640.-120*j
            extent=640. if vi else 525.
            end=640.-480. if vi else 165.
            n=arrival(t,.23+.084*j+.17*axis,.84+.065*j+.156*axis)
            e=ease(t,2.534+.041*j+.05*axis,3.152+.023*j+.047*axis,1.545)
            start=mix(extent,end,n)
            right=mix(extent,end,e)
            if right<=start:continue
            if vi:line0(c,(u,start),(u,right),1.6,BLACK,.42)
            else:line0(c,(start,u),(right,u),1.6,BLACK,.42)
    c.restore()
def side(c,t):
    # The two measurements reach their guides first.
    for j,(s,x,y,dx,dy) in enumerate([('3',345.,727.,0.,116.),('4',631.,421.,131.,0.)]):
        a=arrival(t,.252+.203*j,.741+.245*j,3.551)
        rectclip(c,x-71.,y-52.,142.,107.)
        text(c,s,x+(1.-a)*dx,y+(1.-a)*dy,79.,WHITE,'Semibold',-.05,.5,.5)
        c.restore()
    xf(c,267.,343.,1.,-53.130102)
    rectclip(c,-37.,-55.,74.,81.)
    text(c,'?',0.,0.,103.,WHITE,'Semibold',-.01,.5,.5)
    c.restore();c.restore()
def pointmark(c,t):
    # Only the dot moves in local 4 space. The stroke ends inside the white.
    x,y,k,theta,v=lens(t)
    a=DOT_X+.8*v
    b=DOT_Y+.6*v
    diameter=RADIUS*2.
    p=ease(t,3.115,UI_CUT,1.634)
    dot=sk.Path()
    w=mix(diameter,ENTRANCE[2]*5./k,p)
    h=mix(diameter,ENTRANCE[2]*76./k,p)
    dot.addRoundRect(rect(a-.5*w,b-.5*h,w,h),.5*w*(1.-p),.5*w*(1.-p))
    c.drawPath(dot,paint(WHITE))
    setclip(c,polygon(COUNTER))
    c.drawPath(dot,paint(0x0D0D0D))
    c.restore()
def subject(c,t):
    # The left diagonal of the 4 does the cutting here. The question and
    # the two printed lines briefly share the same face.
    x0,y0=ORIGIN
    edge=x0+420.*FOUR_SCALE
    offset=y0+560.*FOUR_SCALE
    face=polygon([(-512.,y0),(edge,y0),(x0,offset),(x0,1192.),(-512.,1192.)])
    setclip(c,face)
    for j,(s,x,y,h,kern) in enumerate([('Why',86.,199.,251.,-.039),('five?',76.,535.,222.,-.035)]):
        a=ease(t,.203+.163*j,.891+.198*j,1.48)
        if a<=0.:continue
        origin=x+(edge-.75*(y-y0)-x)*(1.-a)
        text(c,s,origin,y,h,BLACK,'Semibold',kern)
    c.restore()
def incipit(c,t,design=0):
    c.clear(color(PAPER))
    x,y,k,theta,v=lens(t)
    frame(c,x,y,k/LEVEL[2],(LEVEL[0]+LEVEL[2]*.8*v,LEVEL[1]+LEVEL[2]*.6*v),theta)
    subject(c,t)
    c.restore()
    travel(c,t)
    mask=four()
    for j in range(18,-1,-1):
        col=tint(0x121314,0xADAFB1,(j/18.)**1.4)
        translated(c,mask,j*1.95,j*1.01,paint(col))
    c.drawPath(mask,gradient([(18,380),(786,682)],[0x2B2C2F,0x000001]))
    facets(c,t,design)
    ledger(c,t)
    side(c,t)
    pointmark(c,t)
    c.restore()
if __name__=='__main__':
    folder=S/'first-a';folder.mkdir(exist_ok=True)
    for i,t in enumerate((0.,.07,.15,.25,.35,.463,.546,.65,.771,.849,.95,1.10,1.33,2.48,2.689,2.845,2.96,2.998,3.027,3.064,3.12,3.19,3.325,3.4)):
        s,c=sheet(640);incipit(c,t)
        encode(folder/f'{i}.png',pixels(s))
