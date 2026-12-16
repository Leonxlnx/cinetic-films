"""Photo-mapped noodles and a shallow bowl, with separate chopsticks and broth.
Original point of view for the City Foodsters plate is 960 x 640 before oversampling.
"""
from light import *
from scipy.interpolate import PchipInterpolator
import drops,neon,vapour

# Coordinates were drawn over Tsukemen noodles being dipped by City Foodsters.
# The sticks and curtain of noodles are in front of the liquid.
PATCHES=[
    [(-6,191.96),(61,192.34),(243,192.91),(376,194.34),(459,196.38),(461.7,197.5),
     (461.6,213.3),(452.7,214.24),(437.1,212.9),(367,211.6),(218,211.25),(14,209.6),(-6,209.6)],
    [(-6,207.3),(104,211.5),(293,216.4),(379,219.5),(451,224.1),(470.15,225.93),(470.,242.3),
     (451.7,242.),(382.,238.1),(236.,230.91),(128.,225.45),(26.,222.78),(-6.,222.25)],
    [(369.6,210),(383,209),(384.5,214.),(388,209),(411.,209),(412.,220),(414.,209),(426.,209),
     (426.8,231.),(423.9,252.),(420.,274.),(418.,291.),(425.,268.),
     (426.3,247.6),(424.,218.),(423.,208.2),(438.,211),(445.2,234.7),(446.8,251.2),
     (445.4,267.1),(444.3,286.2),(445.8,297.6),(449.12,310.5),(450.2,335.),
     (451.,355.1),(453.,366.),(453.5,381.4),(455.1,388.6),(457.8,397.2),
     (461.7,420.),(465.,430.6),(469.3,447.4),(469.92,463.9),(468.1,474.2),(459.7,492.),
     (455.45,499.6),(435.7,501.21),(445.,491.),(451.9,477.4),(452.2,460.59),(448.,427.2),
     (443.1,401.),(440.,384.54),(439.,368.62),(437.,350.5),(433.8,329.9),
     (432.24,302.8),(431.3,297.8),(429.3,308.),(425.,321.5),(422.,339.8),(417.,352.7),
     (415.,365.),(413.91,373.),(419.,392.),(424.2,415.),(428.,434.5),
     (433.8,454.9),(439.3,477.2),(439.1,499.8),(410.,501.),(407.,491.),
     (399.,478.),(396.2,465.),(392.,444.6),(392.,435.6),(385.,424.),
     (379.5,410.),(378.2,397.5),(379.7,376.),(379.,354.),(368.,340.),(364.,327.6),
     (360.9,313.3),(362.,304.),(367.,294.3),(371.,285.),(372.4,277.),
     (373.,264.),(370.1,237.),(369.2,221.),(366.6,217.2)],
]
HOLES=[
    [(424.,246.),(424.5,264.),(418.,282.),(418.5,291.),(419.,269.)],
    [(376.4,302.75),(374.2,315.2),(374.6,321.),(372.9,311.)]
]

def matte(width=4104):
    mask=np.zeros((round(width*2/3),width),dtype=np.uint8)
    for paths,value in [(PATCHES,255),(HOLES,0)]:
        for nodes in paths:
            cv.fillPoly(mask,[np.rint(a(nodes)*width/960).astype(np.int32)],value,lineType=cv.LINE_AA)
    feather=.57*width/960
    return cv.GaussianBlur(mask,(0,0),feather)
def fill(coarse,hole):
    # Normalized color from progressively coarser rings around each holdout.
    # This avoids introducing a hard change of color where the chopsticks lift.
    a=(1.-hole.astype('f4'))[...,None]
    packed=np.concatenate((coarse.astype('f4')*a,a),axis=-1)
    screens=[packed]
    while min(screens[-1].shape[:2])>12:
        screens.append(cv.pyrDown(screens[-1]))
    rebuilt=None
    for level in reversed(screens):
        light=level[...,:3]/np.maximum(.00001,level[...,3:])
        if rebuilt is not None:
            low=cv.pyrUp(rebuilt,dstsize=level.shape[1::-1])
            light=low+(light-low)*level[...,3:]
        rebuilt=light
    cover=cv.GaussianBlur(hole.astype('f4'),(0,0),3.7)[...,None]
    smooth=cv.GaussianBlur(rebuilt,(0,0),5.2)
    return np.clip(rebuilt+(smooth-rebuilt)*cover,0,255).astype('u1')
def sources(s):
    if 'sticks' not in s.bank:
        guard.budget(D)
        raw=np.array(Image.open(D/'source/noodles1.jpg').convert('RGB'))
        mask=matte(raw.shape[1])
        s.bank['sticks']=s.texture(np.dstack((raw,mask)))
        # Conceal the small slivers behind moving noodles. The original photograph
        # supplies every visible pixel of the chopsticks, noodles, bowls and counter.
        w=1680
        coarse=cv.resize(raw,(w,1120),interpolation=cv.INTER_AREA)
        hole=cv.resize(mask,(w,1120),interpolation=cv.INTER_AREA)
        hole=cv.dilate((hole>23).astype(np.uint8),np.ones((10,10),np.uint8))
        plate=fill(coarse,hole)
        s.bank['dipped']=s.texture(plate)
        del coarse,hole,plate
    return dict(front=s.bank['sticks'],clean=s.bank['dipped'],plume=vapour.texture(s))

@cache
def head():
    # Coordinates on the plate in the original 960 x 640 view.
    poses=a([
        # time   cx   cy   distance   focal   rx    ry   rz stop
        [5.26,442.4,347.,241.,1590.,0.,0.,-2.,11.],
        [5.39,442.6,348.,141.,1801.,0.,0.,-1.,9.],
        [5.55,442.7,349.,87.,2012.,0.,0.,.2,8.],
        [5.63,442.8,351.,76.,2091.,0.,0.,.7,8.],
        [5.78,441.4,352.,94.,2068.,0.,0.,.6,8.],
        [6.16,427.,327.,266.,1541.,.55,1.3,-1.7,21.],
        [6.75,424.,319.,382.,1345.,1.4,2.1,-2.4,19.],
        [7.6,429.,330.,421.,1318.,1.8,2.7,-2.8,17.],
        [8.14,439.,334.,467.,1228.,1.4,3.3,-1.7,15.],
        [8.65,468.,350.,505.,1136.,.6,2.,-.75,16.],
        [8.859,461.,331.,437.,1202.,-1.,1.4,-1.36,17.],
        [9.097,449.,257.,231.,1392.,-.8,.03,-.52,20.],
        [9.346,450.,247.,135.,1572.,-.29,.06,.24,16.],
        [9.646,457.,238.,88.,1879.,.24,.22,1.,15.],
        [9.948,459.,236.,79.,1946.,.12,.08,1.1,14.],
        [10.178,461.,237.,88.,1829.,0.,-.24,.51,17.],
        [10.451,461.,230.,114.,1573.,-.3,0.,-.9,27.],
        [10.6,461.,231.,123.,1466.,-.25,0.,-1.,28.],
    ])
    return PchipInterpolator(poses[:,0],poses[:,1:],axis=0)
def pose(t):
    p=head()(min(10.6,max(5.26,t))).tolist()
    # Register the half width of the moving tube with the photographed strand.
    p[2]+=18.*(1.-step(5.355,5.576,t))
    p[1]+=fall(t)*.953
    return Eye(tuple(p[:2]+[0.]),p[2],p[3],tuple(p[4:7]),p[7])
def fall(t):
    free=max(.0,t-9.953)
    return 17.6*free+412.3*free**2
def pendant(t):
    # Invert the noodle shader at the last wet patch of bamboo. A pin on
    # the underside remains stationary in stick coordinates as it rises.
    lift=21.+1.94*math.sin((t-6.1)*4.1)
    y=((289.+lift)*242.29-499.*lift)/289.
    x=463.91-(499.-y)/(289.+lift)*1.9
    z=math.sin(y*.032)*2.1-8.6
    point=v(480.,320.,0.)+v(x-480.,y-320.,z)*(1040.-z)/1040.
    point[2]=z
    radius=2.93+2.812*step(8.711,9.834,t)
    stem=.61+step(8.768,9.75,t)*.63+step(9.662,10.031,t)*.51
    return point,radius,stem
def amber(s,t):
    pin,r,cap=pendant(t)
    pos=pin
    age=max(.0,t-9.953)
    if age>0.:
        pos,r,cap=pendant(9.953)
    tip=pos+v(-.43-.95*age,cap*r+fall(t),1.82+age*.37)
    under=s.bloom.color_attachments[0]
    s.ctx.copy_framebuffer(s.bloom,s.hdr)
    s.mipmap(under)
    center=s.cam.project(tip)
    support=s.cam.project(pin)
    x=s.cam.project(tip+v(r,0.,.0))
    radius=float(np.linalg.norm(x-center))
    s.screen(s.hdr,'brothdrop.glsl',dict(inside=under),closing=.0,landing=.0,
             drop=tuple(map(float,center))+(radius,t-9.953),
             anchor=tuple(map(float,support))+(.057,.0))
def expose(s,t,jitter=(0.,0.)):
    layers=sources(s)
    transfer=5.275<=t<5.636
    if transfer:
        # Keep the actual tube render for the last shower of warm light.
        neon.expose(s,t,2,jitter)
        s.ctx.copy_framebuffer(s.bloom,s.hdr)
    cam=pose(t)
    sh=Shot(t+20.,exposure=.985,glare=.53,rain=0.,grain=.88)
    s.start(cam,sh,jitter)
    s.screen(s.hdr,'food.glsl',dict(**layers,sign=s.bloom.color_attachments[0]),
             advance=t,angle=float(t>5.633))
    if t>=8.74:amber(s,t)
def run(s,t,jitter=(0.,0.)):
    if t<5.276:neon.expose(s,t,2,jitter)
    else:expose(s,t,jitter)

if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--fine',action='store_true')
    parser.add_argument('--label',default='bowl')
    args=parser.parse_args()
    t0=time.monotonic();s=Stage(args.width,args.fine)
    for t in args.times or [5.39,5.62,6.1,7.,8.34]:
        guard.budget(D)
        s.frame();run(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
        print(t,round(time.monotonic()-t0,2),flush=True)

