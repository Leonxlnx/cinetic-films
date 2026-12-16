"""A sub-beat becomes four black levers. The motion is a deliberate visual metaphor,
not an Ableton hardware model. Dimensions project from the UI at the join."""
from cinema import *
from instrument import *
from sync import *
from repetitions import BAR_GATE,BAR_PITCH,BAR_WIDTH,BAR_HEIGHT

UNIT=BAR_GATE/1920.
SEP=UNIT*BAR_PITCH
BW=UNIT*BAR_WIDTH
BH=UNIT*BAR_HEIGHT
CENTRES=[(j-1.5)*SEP for j in range(4)]

def cospring(radius=.161,wire=.02,z0=-.481,z1=.178,turns=5.,phase=0.,n=8,k=164,material=BRASS):
    # Analytic helix. The front and rear highlight bands stay continuous.
    p=np.linspace(0.,2*pi*turns,k,dtype='f')+phase
    a=np.linspace(0.,2*pi,n,endpoint=False,dtype='f')
    cp=np.cos(p);sp=np.sin(p)
    tang=np.array([-sp,cp,np.full_like(sp,(z1-z0)/(2*pi*turns*radius))]).T
    tang/=np.linalg.norm(tang,axis=1,keepdims=True)
    rd=np.array([cp,sp,sp*0]).T
    zz=np.cross(tang,rd)
    normals=rd[:,None,:]*np.cos(a)[None,:,None]+zz[:,None,:]*np.sin(a)[None,:,None]
    spine=np.array([radius*cp,radius*sp,np.linspace(z0,z1,k,dtype='f')]).T
    v=np.empty((k,n,8),'f')
    v[:,:,0:3]=spine[:,None,:]+wire*normals
    v[:,:,3:6]=normals
    v[:,:,6]=material;v[:,:,7]=1.
    m=Mesh();m.add(v.reshape(-1,8),quads(k,n));return m

def guide(quality):
    m=Mesh();n=64 if quality else 40
    m.ring(.216,-.025,.035,.012,RUBBER,n)
    m.ring(.191,.021,.081,.013,6,n)
    m.ring(.168,.065,.113,.015,2,n,inside=.138)
    m.ring(.126,.072,.118,.007,3,n)
    m.ring(.124,.107,.116,.002,7,n,inside=.101)
    m.ring(.091,.098,.118,.002,1,n)
    return m
def carriage4(quality):
    m=Mesh()
    n=48 if quality else 32
    # Return post and armature. These move with the black key.
    m.block(BW*.962,BH*.976,-.191,-.093,.064,.021,14,7)
    m.block(BW*.923,BH*.942,-.219,-.164,.052,.007,2)
    m.block(BW*.879,BH*.932,-.239,-.207,.052,.009,3)
    for y in (-.351,.351):
        p=(0,y,0.)
        m.ring(.193,-.299,-.194,.012,BLACK,n,pos=p)
        m.ring(.141,-.314,-.297,.004,7,n,pos=p)
        m.ring(.134,-.338,-.309,.008,2,n,pos=p)
        m.ring(.077,-1.765,-.224,.011,2,n,pos=p)
        m.ring(.085,-.509,-.342,.008,3,n,pos=p)
        m.ring(.091,-.406,-.393,.004,20,n,pos=p)
    return m
def button(quality):
    m=Mesh()
    m.block(BW,BH,-.138,.0,UNIT*11.3,.019,18,8)
    return m
def under4(quality):
    m=Mesh();q=guide(quality)
    m.block(6.82,3.911,-.521,.0,.187,.041,17,8)
    m.block(6.827,3.907,-.642,-.505,.202,.024,6,8)
    m.block(6.821,3.903,-.661,-.613,.201,.01,2,8)
    m.block(6.789,3.80,-.787,-.633,.203,.027,15,8)
    for x in CENTRES:
        b=Mesh();b.block(BW+.092,BH+.087,-.025,.013,.069,.007,1,6)
        b.block(BW-.065,BH-.063,-.018,.029,.045,.005,3,6)
        m.include(b,(x,0.,0.))
        for y in (-.351,.351):m.include(q,(x,y,.0))
    return m
def rising_spring(quality):
    return cospring(.142,.017,0.,1.,7.25,0.,9 if quality else 6,288 if quality else 146,20)

def four_fixtures(studio):
    studio.factories.update(fourTop=button,fourBase=under4,fourPost=carriage4,
                            brassSpring=rising_spring)

def orbit(aim,dist,side,elev,roll,fov,iris=.015,focus=0.):
    a,e=radians(side),radians(min(89.999,elev))
    pos=np.array(aim)+np.array([sin(a)*cos(e),-cos(a)*cos(e),sin(e)])*dist
    return Camera(tuple(pos),aim,roll,fov,iris,focus)

def motion_gate(b):
    p=soft(b,52.,54.7)
    view=orbit((.14*sin(p*pi),-.012*p,.136+.490*p),
               mix(BAR_GATE/(2*tan(radians(47./2))),5.77,p),-28.*p,90.-66.*p,-7.*p,47.-5.*p,.013*p)
    return view

def repeater(b):
    q=smooth(b,52.,52.97)
    ex=Exposure(gain=1.,vignet=.242*q,grain=1.86*q,dimmer=1.-.2*q,background=(.003,.0031,.0036,0.),
                key=(-.995,.34,.682),target=(.012,-.11,.417),extent=7.4,flat=1.-q,profile=1)
    scene=[Item('fourBase')]
    for j,x in enumerate(CENTRES):
        lift=arrival(b,52.07+j*.141,53.42+.111*j,2.77)
        kick=soft(b,52.842,53.)*(1.-arrival(b,53.,53.59,2.)) if j==0 else 0.
        stroke=55.+.0625*j
        tap=soft(b,stroke-.146,stroke)*(1.-arrival(b,stroke,stroke+.51,2.5))
        ret=max(0.,b-stroke)
        damp=sin(ret*24.)*exp(-ret*6.2) if ret>0. else 0.
        height=.136+lift*(1.025-.311*kick-.57*tap+.083*damp)
        top=transform((x,0,height))
        scene.append(Item('fourTop',top))
        if lift>.03:scene.append(Item('fourPost',top))
        if height>.337:
            for y in (-.351,.351):
                pose=transform((x,y,.085),scale=(1.,1.,max(.038,height-.366)))
                scene.append(Item('brassSpring',pose))
    from switches import spring_camera
    return spring_camera(b),ex,Sounding(),scene

