"""A square made of four right triangles and exactly 25 units of white."""
from paper import *
FOUR_RING=[(420,0),(735,0),(735,640),(847,640),(847,821),(735,821),(735,1000),(525,1000),(525,821),(0,821),(0,560)]
COUNTER=[(525,640),(165,640),(525,160)]
# Register both takes to the same piece of type. These are the location
# of its top left, its printed scale, and the length of one drawn unit.
ORIGIN=(873.,32.)
FOUR_SCALE=1.078
FOUR_UNIT=120.
def four_xy(x,y):
    return ORIGIN[0]+x*FOUR_SCALE,ORIGIN[1]+y*FOUR_SCALE
FOUR_POSE=(*four_xy(*COUNTER[0]),FOUR_UNIT*FOUR_SCALE,0.)
FIVE_ORIGIN=(525.-2.1*FOUR_UNIT,640.-2.45*FOUR_UNIT)
@lru_cache(None)
def four():
    p=polygon(FOUR_RING)
    polygon(COUNTER,p)
    p.setFillType(sk.PathFillType.kEvenOdd)
    return p
# The corner followed by an oriented 3-step vector then the 4-step vector.
def layout(up=0.,right=0.,down=0.):
    return [
        ((0.,3.-3.*up),(3.,0.),(.0,4.)),
        ((7.,0.),(.0,3.),(-4.,.0)),
        ((3.+4.*right,7.),(-3.,.0),(.0,-4.)),
        ((3.-3.*down,3.+4.*down),(.0,-3.),(4.,.0))]
def vertices(spec,u=1.):
    (x,y),(a,b),(m,n)=spec
    return [(x*u,y*u),((x+a)*u,(y+b)*u),((x+m)*u,(y+n)*u)]
def slab(c,spec,u,index,design=0,wave=0.):
    pts=vertices(spec,u)
    start,short,long=pts
    plate=polygon(pts)
    mid=((short[0]+long[0])*.5,(short[1]+long[1])*.5)
    colors=[(0x080809,0x353639),(0x1B1B1C,0x060607),(0x141415,0x303033),(0x29292C,0x080809)]
    c.drawPath(plate,gradient([start,mid],colors[index]))
    setclip(c,plate)
    # A lenticular field behind each ruled face. Each line is a
    # geometrically similar copy of the hypotenuse.
    if design!=2:
        sh=0. if wave==0. else wave
        strips=29 if design==0 else 48
        for j in range(1,strips):
            k=j/strips
            h=.086+.111*min(1.,sh)
            beam=exp(-((k-.37-.21*sh)*6.8)**2)
            band=exp(-((k-.71-.21*sh)*31.)**2)
            a=(mix(start[0],short[0],k),mix(start[1],short[1],k))
            b=(mix(start[0],long[0],k),mix(start[1],long[1],k))
            if design==0:
                line0(c,a,b,(.016+.015*beam)*u,WHITE,h+.21*beam+.15*band)
                line0(c,a,b,.006*u,BLACK,.78)
            else:line0(c,a,b,(.004+.028*beam)*u,WHITE,.07+.94*beam)
    # Sharply milled leading edge and one fine reflected key.
    line0(c,short,long,.032*u,0x020204,.82)
    line0(c,short,long,.016*u,0xFFFFFF,.53)
    c.restore()
def cells(c,x,y,n,u,number,negative=False,tone=0):
    base=PAPER if not negative else BLACK
    ink=BLACK if not negative else PAPER
    # Fine internal separations keep the integer area legible.
    size=n*u
    square(c,x,y,size,base)
    for i in range(1,n):
        line0(c,(x+i*u,y),(x+i*u,y+size),.013*u,ink,.384)
        line0(c,(x,y+i*u),(x+size,y+i*u),.013*u,ink,.384)
    if number:
        word=text(c,number,x+size*.5,y+size*.5,size*(.612 if len(number)==1 else .462),ink,'Heavy',-.018,.5,.5)
        if tone:
            setclip(c,word)
            for i in range(1,n):
                line0(c,(x+i*u,y),(x+i*u,y+size),.014*u,base,.69)
                line0(c,(x,y+i*u),(x+size,y+i*u),.014*u,base,.69)
            c.restore()
def diagram(c,x,y,size,t=0.,design=0,labels=True):
    u=size/7
    a=step(t,0.,.46);b=step(t,.46,1.)
    xf(c,x,y)
    square(c,0.,0.,size,PAPER)
    if t<=0.:
        cells(c,0.,0.,3,u,'9' if labels else '',tone=design==1)
        cells(c,3*u,3*u,4,u,'16' if labels else '',tone=design==1)
    if t>=.46:
        xf(c,3*u,0.,1.,degrees(atan2(3,4)))
        cells(c,0.,0.,5,u,'25' if labels and (t>=.94 or t<=.46) else '',tone=design==1)
        c.restore()
    placements=layout(a,a,b)
    for j in [0,2,1,3]:slab(c,placements[j],u,j,design,t)
    c.drawRect(rect(0.,0.,size,size),stroke(None,BLACK,1.,2.8))
    c.restore()
def carved(c,design):
    c.clear(color(PAPER))
    # A screen-filling right angle cut into the counter of a numeral.
    xf(c,*ORIGIN,FOUR_SCALE)
    q=four()
    for j in range(19,-1,-1):
        col=tint(0x121314,0xADAFB1,(j/19.)**1.4)
        translated(c,q,j*1.95,j*1.01,paint(col))
    c.drawPath(q,gradient([(18,380),(786,682)],[0x2B2C2F,0x000001]))
    if design==1:
        setclip(c,q)
        for i in range(8,66):
            g=1.+i*.03
            face=transform(polygon(COUNTER),405.*(1.-g),520.*(1.-g),g)
            c.drawPath(face,stroke(face,WHITE,.059+.289*exp(-((i-24.)/6.)**2),.9+.9*exp(-((i-24.)/6.)**2)))
        c.restore()
    home=polygon(COUNTER)
    setclip(c,home)
    c.drawPath(home,paint(PAPER))
    for i in range(1,4):
        line0(c,(525-120*i,145),(525-120*i,641),1.6,BLACK,.42)
        line0(c,(135,640-i*120),(535,640-i*120),1.6,BLACK,.42)
    c.restore()
    text(c,'4',631,421,79,WHITE,'Semibold',-.05,.5,.5)
    text(c,'3',345,727,79,WHITE,'Semibold',-.05,.5,.5)
    xf(c,267,343,1.,-53.130102)
    text(c,'?',0,0,103,WHITE,'Semibold',-.01,.5,.5)
    c.restore()
    c.restore()
    text(c,'Why',86,199,251,BLACK,'Semibold',-.039)
    text(c,'five?',76,535,222,BLACK,'Semibold',-.035)
def shot(c,j):
    if j<2:carved(c,j);return
    p=((j-2)%3)*.5
    design=(j-2)//3
    c.clear(color(PAPER))
    if p==0.:
        text(c,'What’s',82,297,144,BLACK,'Display',-.027)
        text(c,'left?',82,507,209,BLACK,'Strong',-.023)
    elif p==.5:
        text(c,'Same',79,312,166,BLACK,'Display',-.027)
        text(c,'pieces.',82,537,189,BLACK,'Strong',-.023)
    else:
        text(c,'Same',79,312,166,BLACK,'Display',-.027)
        text(c,'area.',76,535,188,BLACK,'Strong',-.023)
    diagram(c,984,110,860,p,design,True)
def study():
    folder=S/'draft';folder.mkdir(exist_ok=True)
    for j in range(8):
        s,c=sheet(896)
        shot(c,j)
        encode(folder/f'{j}.png',pixels(s))
if __name__=='__main__':study()
