"""The area transfer. Each shutter uncovers a unit-determinant transformation
of what it covers. The final exposed rectangle grows in the tilted coordinates.
"""
from proof import *
STEP_ANGLE=degrees(atan2(3,4))
# Faces meeting at the hypotenuse have different reflected values. Keep
# the shared cut visible when two very dark triangles are seen on a phone.
GRAPHITE=[(0x181818,0x424243),(0x1F1F20,0x080809),(0x080809,0x1F1F20),(0x404041,0x202021)]
LIP=.048
DEPTH=.070
def para(c,a,b,d,e,f,g):
    c.save()
    c.concat(sk.Matrix.MakeAll(a,b,d,e,f,g,0,0,1))
def rectclip(c,x,y,w,h):
    c.save();c.clipRect(rect(x,y,w,h),doAntiAlias=True)
def patch(c,n,u,value='',number=1.,grid=1.,reverse=False,detail=0.):
    paper,ink=(PITCH,WHITE) if reverse else (WHITE,BLACK)
    size=n*u
    square(c,0.,0.,size,paper)
    for k in range(1,n):
        line0(c,(u*k,0.),(u*k,size),.017*u,ink,.45*grid)
        line0(c,(0.,u*k),(size,u*k),.017*u,ink,.45*grid)
    if value and number>0.:
        h=size*(.587 if len(value)==1 else .451)
        q=text(c,value,size*.5,size*.5,h,ink,'Heavy',-.009,.5,.5,opacity=number)
        if detail:
            setclip(c,q)
            for k in range(1,n):
                line0(c,(u*k,0.),(u*k,size),.011*u,paper,.47*detail)
                line0(c,(0.,u*k),(size,u*k),.011*u,paper,.47*detail)
            c.restore()
def transfer(c,u,a,b,z,amount=1.,val=1.,grid=1.,stencil=False):
    # The first slit displaces only the rows physically covered by its face.
    # An equal area sweeps into view behind the hypotenuse.
    para(c,1.,0.,0.,-4./3,1.,4*u)
    patch(c,3,u,'9',amount,grid,stencil,.42)
    c.restore()
    para(c,1.,-.75,3*u,0.,1.,3*u)
    patch(c,4,u,'16',amount,grid,stencil,.42)
    c.restore()
    if a<1.:
        rectclip(c,0.,0.,3*u,3.*(1.-a)*u)
        patch(c,3,u,'9',amount,grid,stencil,.82)
        c.restore()
    if b<1.:
        rectclip(c,(3+4*b)*u,3*u,4*(1-b)*u,4*u)
        xf(c,3*u,3*u)
        patch(c,4,u,'16',amount,grid,stencil,.82)
        c.restore();c.restore()
    if z>0.:
        xf(c,3*u,0.,1.,STEP_ANGLE)
        rectclip(c,0.,0.,5*u,5*z*u)
        patch(c,5,u,'25',val,grid,stencil,.36)
        c.restore()
        c.restore()
def slat(c,spec,u,index,phase=0.,speed=0.,design=0,previous=None,progress=1.):
    pts=vertices(spec,u)
    home,short,long=pts
    plate=polygon(pts)
    mid=((short[0]+long[0])*.5,(short[1]+long[1])*.5)
    light=[(0xBFBFC0,0xFEFEFF),(0xF9F9FA,0xCCCCCD),(0xE0E0E1,0xFCFCFD),(0xFFFFFF,0xCACACB)]
    colors=light if design==1 else GRAPHITE
    key=BLACK if design==1 else WHITE
    fill=WHITE if design==1 else BLACK
    blend=colors[index] if previous is None else [tint(a,b,progress) for a,b in zip(colors[previous],colors[index])]
    c.drawPath(plate,gradient([home,mid],blend))
    setclip(c,plate)
    # Counted facets, all parallel to the moving diagonal. The gleam walks
    # their length as the pieces slide. The geometry itself never scales.
    strips=24
    face_id=index if previous is None else mix(previous,index,progress)
    band=.53+.59*sin(phase+.82*face_id)
    for j in range(1,strips):
        t=j/strips
        u0=(mix(home[0],short[0],t),mix(home[1],short[1],t))
        u1=(mix(home[0],long[0],t),mix(home[1],long[1],t))
        focus=exp(-((t-band)*8.)**2)
        q=.026+.16*focus+.19*speed*focus
        line0(c,u0,u1,(.019+.026*focus)*u,key,q)
        line0(c,u0,u1,(.006+.008*focus)*u,fill,.5)
    line0(c,short,long,DEPTH*u,fill,.997)
    line0(c,short,long,LIP*u,key,.914)
    for k in range(1,3):
        q=(home[0]+k*(short[0]-home[0])/3,home[1]+k*(short[1]-home[1])/3)
        p=(q[0]+.019*(long[0]-home[0]),q[1]+.019*(long[1]-home[1]))
        line0(c,q,p,.017*u,key,.727)
    for k in range(1,4):
        q=(home[0]+k*(long[0]-home[0])/4,home[1]+k*(long[1]-home[1])/4)
        p=(q[0]+.026*(short[0]-home[0]),q[1]+.026*(short[1]-home[1]))
        line0(c,q,p,.017*u,key,.727)
    c.restore()
def register(c,u,a,b,z,phase=0.,speed=0.,design=0,labels=1.,total=1.,grid=1.,drag=True,imprint=None):
    size=7*u
    rectclip(c,0.,0.,size,size)
    square(c,0.,0.,size,BLACK if design==1 else WHITE)
    transfer(c,u,a,b,z,labels,total,grid,design==1)
    if imprint is not None:imprint(c)
    active=layout(a,b,z)
    if drag:
        for i in [0,2,1,3]:
            q=polygon(vertices(active[i],u))
            translated(c,q,-.048*u,.07*u,paint(0x030304,.28,0.,.068*u))
    for j in [0,2,1,3]:slat(c,active[j],u,j,phase,speed,design)
    c.restore()
    c.drawRect(rect(0.,0.,size,size),stroke(None,WHITE if design==1 else BLACK,1.,.026*u))
def optic(c,t,k):
    tone=k%2
    paper,ink=((PITCH,WHITE) if tone else (PAPER,BLACK))
    c.clear(color(paper))
    a=ease(t,.90,1.65,1.84)
    b=ease(t,1.12,1.82,1.79)
    z=ease(t,2.01,2.938,2.11)
    speed=max(4*a*(1-a),4*b*(1-b),4*z*(1-z))
    angle=STEP_ANGLE
    r=ramp(t,3.45,4.63)
    px=960.;py=540.
    if k<=1:
        # The side figures move on the parallel to the right-angled slide.
        xf(c,46.,984.-1192.*a,1.,-90.)
        text(c,'3',0.,0.,340.,ink,'Heavy',-.01)
        text(c,'2',288.,0.,121.,ink,'Strong',-.01)
        c.restore()
        xf(c,1851.,91.+1192.*b,1.,90.)
        text(c,four(),0.,0.,324.,ink)
        text(c,'2',285.,0.,117.,ink,'Strong',-.01)
        c.restore()
    else:
        xf(c,62.,-1475.*a)
        text(c,'3',0.,65.,610.,ink,'Heavy',-.029)
        text(c,'2',41.,710.,173.,ink,'Strong',-.02)
        c.restore()
        xf(c,1334.+1475.*b,0.)
        text(c,four(),0.,359.,611.,ink)
        text(c,'2',258.,135.,174.,ink,'Strong',-.02)
        c.restore()
    size=905.+r*456.
    u=size/7
    xf(c,px,py,1.,-r*angle)
    c.translate(-size*.5,-size*.5)
    register(c,u,a,b,z,t*2.25,speed,tone,1.-ramp(t,1.6,1.98),1.,1.)
    c.restore()
if __name__=='__main__':
    folder=S/'optic-a';folder.mkdir(exist_ok=True)
    for k in range(4):
        for j,t in enumerate((.192,1.388,1.89,2.418,2.74,3.415,4.73)):
            s,c=sheet(640)
            optic(c,t,k)
            encode(folder/f'{k}-{j}.png',pixels(s))
