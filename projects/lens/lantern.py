"""Layered moving fixtures over the lane. The words are paint on the pleats."""
from lettering import *
from scipy.interpolate import PchipInterpolator
import neon

def imprints(stage):
    if 'words' in stage.bank:return stage.bank['words']
    plates=[]
    for label in ('I came','for the'):
        page,c=sheet(704,524,2.)
        if label=='I came':
            size=191.
            w=width('came',size,700,-.031,grade=107.)
            type_on(c,'I',342.-.5*w,260.,size,700,track=-.031,grade=107.,slant=-.034,align=1.)
            # The cap and the x-height sit on the same baseline.
            type_on(c,'came',391.-.5*w,326.,size,700,track=-.031,grade=107.,slant=-.034,align=0.,baseline=True)
        else:
            type_on(c,label,352,260.,197,700,track=-.038,grade=107.,slant=-.034)
        plates.append(inked(page)[:,:,0])
    page,c=sheet(704,524,2.)
    for j in range(2):
        rr(c,52,84.+j*350,600,4.4,1,W)
    # A seal built from a small bowl, its foot and rising strands.
    for x in (318,351,384):
        path(c,[(x-5,237),(x+31,205,x-22,184,x+5,158)],7.6,i=W)
    path(c,[(252,266),(450,266),(439,344,263,352,252,266)],i=W,closed=True)
    rr(c,309,336,84,11,4,W)
    disk(c,351,262,134,W,stroke=6.2)
    plates.append(inked(page)[:,:,0])
    texture=stage.texture(np.dstack(plates))
    stage.bank['words']=texture
    return texture

@cache
def bulb(nx,ny):
    coords=uv(nx,ny)
    theta=(coords[...,0]-.5)*TAU
    y=coords[...,1]*2.-1.
    r=np.power(1.-.929*y**6,.36)
    x=np.sin(theta)*r
    z=np.cos(theta)*r
    p=np.stack((x,y,z),axis=-1)
    n=unit(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
    return p,n,coords
def electric_type(s):
    if 'electric' in s.bank:return s.bank['electric']
    page,c=sheet(1576,646,2.)
    type_on(c,'lights.',788,330,522,700,track=.025,grade=138.,slant=-.028)
    s.bank['electric']=s.texture(inked(page))
    return s.bank['electric']
def ring(s,r,y,h,colour,style=(1,.72,0)):
    count=72 if s.fine else 40
    mesh=uv(count,1)
    t=mesh[...,0]*TAU
    q=np.stack((r*np.sin(t),y+(mesh[...,1]-.5)*h,r*np.cos(t)),axis=-1)
    n=np.stack((np.sin(t),np.zeros_like(t),np.cos(t)),axis=-1)
    s.add(q,n,mesh,colour,style)
def cap(s,r,cy,top,colour):
    mesh=uv(60 if s.fine else 35,1)
    theta=mesh[...,0]*TAU
    radius=r*mesh[...,1]
    q=np.stack((radius*np.sin(theta),np.full_like(radius,cy),radius*np.cos(theta)),axis=-1)
    s.add(q,(0.,top,0.),mesh,colour,(1.,.52,0.))
def shade(s,t,center,rad,height,cell,on,twist,seed=0):
    # The pivot is above the body. Roll moves the shade on the same arc
    # as its suspension instead of spinning around its printed center.
    gust=3.12*math.exp(-((t-5.15)/.45)**2)-2.46*math.exp(-((t-5.86)/.52)**2)
    hover=1.74*math.sin(1.63*t+seed)+gust*(1.+.093*math.sin(seed))
    x,y,z=center
    with s.group(trs(x,y-1.6*height,z,rz=hover,rx=hover*.33)):
        neon.rod(s,(0,-1575,0),(0,.62*height,0),5.4,neon.RUBBER,.18)
        with s.group(trs(0,1.6*height,0,ry=twist)):
            big=rad>225
            g,n,coord=bulb(109 if big else 51,71 if big else 35)
            scale=v(rad,height,rad)
            color=(1.,.607,.25) if cell<2 else (1.,.072,.013)
            s.add(g*scale,n/scale,coord,color,(8.+cell,on,seed))
            for k in (-1,1):
                cap(s,rad*.407,k*(height+18),k,(.074,.042,.024))
                ring(s,rad*.407,k*height,36.,(.066,.026,.014))
                ring(s,rad*.413,k*(height+13.),5.,neon.COPPER)
                ring(s,rad*.414,k*(height-11.),4.,neon.RUBBER)
                if big:
                    ring(s,rad*.426,k*(height-7.),2.1,neon.COPPER)
                    ring(s,rad*.432,k*(height-3.),3.8,neon.DARK)
@cache
def eye_path():
    poses=a([
        [3.8,-335.,32.,196.,347.,1410.,10.,-14.,6.,19.],
        [4.,-337.,18.,160.,492.,1330.,10.,-11.,4.,17.],
        [4.39,-339.,-39.,103.,947.,1260.,6.,-4.,2.,18.],
        [4.73,-334.,-42.,148.,1076.,1344.,4.,-1.,.6,17.],
        [4.98,-306.,-37.,135.,1152.,1355.,2.,1.,-1.,13.],
        [5.36,-43.,-4.,136.,1574.,1345.,0.,4.,-4.,11.],
        [5.71,-7.,-4.,112.,1650.,1451.,-2.,6.,-5.,13.],
        [6.11,8.,1.,102.,1669.,1540.,-4.,6.,-3.,13.],
        [6.34,18.,2.,84.,1854.,1507.,-3.,5.,-1.,14.],
        [6.61,8.,-63.,-58.,2913.,1193.,-4.,1.,1.,21.],
        [6.82,-161.,-662.,-51.,5926.,1060.,-5.,0.,6.,23.],
        [7.03,-1207.,-3595.,-28.,15840.,1075.,-9.,-7.,8.,19.],
        [7.23,-2200.,-8631.,-56.,25325.,1010.,-5.,-13.,4.,14.],
        [7.51,-635.,-11513.,-104.,32691.,1006.,-1.,-7.,-2.,11.],
        [7.86,201.,-12216.,-156.,35280.,1016.,2.,-3.,-4.,12.],
        [8.44,593.,-12632.,-196.,36710.,1021.,3.,5.,-3.,13.],
        [8.74,209.,-12634.,-211.,37131.,1032.,3.,8.,-2.,13.],
        [9.18,-9698.,-13000.,-211.,37901.,1071.,8.,22.,3.,13.]
    ])
    return PchipInterpolator(poses[:,0],poses[:,1:],axis=0)
def pose(t):
    x=eye_path()(float(np.clip(t,3.8,9.18))).tolist()
    return Eye(tuple(x[:3]),x[3],x[4],tuple(x[5:8]),x[8])
def expose(s,t,jitter=(0.,0.)):
    cam=pose(t)
    if t<3.8:
        cam.distance+=431.*(1.-step(3.018,3.8,t))
    sh=Shot(t,exposure=.95,glare=.64,rain=.57)
    s.start(cam,sh,jitter)
    city=s.photo('city','city2.jpg',2200)
    s.screen(s.hdr,'market.glsl',dict(plate=city,message=electric_type(s)))
    stamp=imprints(s)
    for k in range(-4,5):
        d=k*857.
        shade(s,t,(d,-98.+52.*(k%2),-904.),344.,451.,2,.41+math.sin(t*1.54+k)*.009,53+7.*k,k*1.27)
    for j in [*range(-3,-1),*range(2,4)]:
        shade(s,t,(j*526.,-61.+j*22.,17.),305.,379.,2,.9,59+9*j,4.1*j)
    spin=151.*(1.-step(3.78,4.51,t))+math.sin(t*2.7)*2.8+6.6*step(4.9,5.47,t)
    roll=-167.*(1.-step(4.61,5.41,t))+math.sin(t*2.73+.3)*3.1-15.
    accent=step(3.98,4.47,t)
    shade(s,t,(-346.,-48.,4.),300.,361.,0,.79+.21*accent,spin,.73)
    shade(s,t,(339.,34.,-50.),302.,354.,1,.163+.81*step(4.91,5.29,t),roll,2.4)
    for x,y,z in [(-1439.,-631.,0.),(.0,-715.,-300.),(611.,-768.,-639.)]:
        neon.cable(s,(x-2700.,y,z),(x+3050.,y+60.,z-363.),238.,7.3)
    s.draw(textures=dict(art=stamp),event=(0.,step(6.711,7.248,t),0.,0.))
if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='light')
    args=parser.parse_args()
    t0=time.monotonic();s=Stage(args.width)
    for t in args.times or [4.,4.5,5.,5.4,6.1]:
        guard.budget(D);s.frame();expose(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
        print(t,round(time.monotonic()-t0,2),flush=True)

