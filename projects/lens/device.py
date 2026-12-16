"""Lens camera, surface optics, physical device, and a single translation."""
from light import *
from scipy.interpolate import PchipInterpolator
import controls,shop,noren

SWITCH=13.73333
TAKE=16.25
READ=16.911
@cache
def path():
    # time, sensor anchor, frame distance, roll and viewing yaw/pitch.
    table=a([
        [12.181,224.,-591.,2160.,-13.,15.,-10.],
        [12.408,236.,-401.,1894.,-10.,12.,-8.],
        [12.794,206.,415.,1731.,-5.,7.,-4.],
        [13.074,203.,462.,1511.,-3.,4.,-2.],
        [13.306,206.,773.,666.,1.4,-5.,2.],
        [13.6,213.,799.,603.,.3,-4.,2.],
        [13.873,216.,801.,589.,-.86,-2.,1.],
        [14.078,210.,729.,642.,-.839,-1.,-.6],
        [14.279,206.,446.,1046.,-.52,2.,-3.],
        [14.542,205.,159.,701.,1.,3.,1.],
        [14.872,207.,129.,599.,.3,2.,2.],
        [15.244,209.,130.,571.,-.32,1.,.04],
        [15.413,207.,149.,641.,-.77,-1.,.31],
        [15.689,201.,448.,1062.,-3.,-4.,-2.],
        [15.93,203.,695.,819.,-1.,-2.,1.],
        [16.12,207.,749.,707.,.77,3.,2.],
        [16.295,208.,755.,683.,1.,3.,1.],
        [16.551,206.,457.,804.,.45,3.,.56],
        [16.721,206.,416.,618.,-.52,-2.,-.78],
        [17.158,206.,416.,618.,-.52,-2.,-.78],
        [17.396,206.,416.,523.,-.64,-3.,-1.],
        [17.67,206.,416.,497.,.3,-5.,0.],
        [17.888,206.,458.,629.,1.,-6.,-.7],
        [18.159,206.,748.,856.,.54,-2.,-1.],
        [18.413,204.,805.,692.,-.2,4.,1.],
        [18.734,206.,788.,709.,-.65,5.,.66],
        [19.053,207.,549.,1510.,-3.5,9.,-3.],
        [19.257,208.,462.,1794.,-6.,12.,-8.],
        [19.533,267.,-112.,1478.,-11.,26.,-14.],
        [19.745,393.,-704.,1064.,-17.,29.,-23.],
        [20.1,458.,-1110.,927.,-21.,34.,-27.]
    ])
    return PchipInterpolator(table[:,0],table[:,1:],axis=0)
def pose(t):
    x,y,d,roll,yaw,pitch=path()(float(np.clip(t,12.181,20.1))).tolist()
    return Eye((x-206.,y-458.,0.),d,2020.,(pitch,yaw,roll),0.)
def capture(t):
    t=min(t,TAKE)
    rise=1.-step(12.58,13.11,t)
    hold=step(13.13,15.46,t)
    # A small hand adjustment puts all the letters between the guides.
    x=39.+11.*(1.-hold)+17.*rise+3.1*math.sin(1.63*t)
    y=-29.+rise*212.+4.4*math.cos(2.4*t)
    return Eye((x,y,107.),1016.-67.*hold,941.+29.*hold,
            (1.+3.*rise,-2.+2.21*math.cos(t),2.71-.53*math.sin(3.393*t)),5.)
def screen_source(s,t,jitter):
    if 'monitor' not in s.bank:
        w=864 if s.fine else 536
        s.bank['monitor']=s.target((w,w*916//412),z=True)
    main=s.hdr;gate=s.gate
    target=s.bank['monitor']
    s.hdr=target;s.gate=(412.,916.)
    live=min(t,TAKE)
    fade=step(READ-.011,READ+.166,t)
    shop.restaurant(s,live,capture(live),(0.,0.),translated=fade)
    s.hdr=main;s.gate=gate
    tex=target.color_attachments[0]
    s.mipmap(tex)
    return tex
def room(t):
    start=shop.settle(t)
    lift=step(12.25,12.946,t)
    f=step(12.29,13.377,t)
    fr=step(18.86,19.833,t)
    thrust=step(19.272,20.056,t)
    x=start.center[0]-36.*lift+9.*fr
    y=start.center[1]-41.*lift
    return Eye((mix(x,93.,thrust),mix(y,-222.,thrust),107.+19.*thrust),
             mix(1448.-199.*lift+21.*fr,426.,thrust),1415.+147.*lift,
             (1.+4.*lift, -2.+6.*lift-23.*thrust,1.-4.26*lift-11.*thrust),18.,1294.*f*(1.-step(19.235,19.718,t)))
def homography(cam):
    # Project [phone x, phone y, 1] to homogeneous normalized film coordinates.
    turn=cam.rotation.astype('f8')
    turn[:,2]=-turn[:,:2]@np.asarray(cam.center[:2])
    turn[0]*=cam.lens/1920.
    turn[1]*=cam.lens/1080.
    turn[2]*=-1.
    turn[2,2]+=cam.distance
    return turn
def expose(s,t,jitter=(0.,0.)):
    if t<12.222:
        noren.expose(s,t,jitter)
        return
    eye=pose(t)
    view=screen_source(s,t,jitter)
    shop.restaurant(s,t,room(t),jitter,rain=.33,lit=step(19.677,19.961,t))
    chrome=controls.art(s)
    def finish(texture,weight):
        # Extend the gate so the first and last sub-pixels can see off-screen.
        if 'plane' not in s.bank:
            s.bank['plane']=s.target((s.w+56,s.h+56))
        layer=s.bank['plane']
        pad=(float(s.w+56)/s.w,float(s.h+56)/s.h)
        s.screen(layer,'device.glsl',dict(preview=view,**chrome),border=pad,
              rotation=eye.rotation,observer=eye.position,objective=eye.lens,
              cues=(SWITCH,TAKE,READ,14.936))
        center=homography(eye)
        def move(delta):
            return a(center@np.linalg.inv(homography(pose(t+delta))))
        s.screen(s.negative,'exposure.glsl',
             dict(scene=texture,subject=layer.color_attachments[0]),additive=True,
             weight=weight,border=pad,nearTime=move(-.5*s.temporal),farTime=move(.5*s.temporal))
    s.after_light=finish
if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='lens')
    args=parser.parse_args()
    t0=time.monotonic();s=Stage(args.width)
    for t in args.times or [12.8,13.2,13.49,14.04,14.87,15.98,16.75,17.4,18.54]:
        guard.budget(D);s.frame();expose(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
        print(t,round(time.monotonic()-t0,2),flush=True)

