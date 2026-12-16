"""Hand-sewn cloth at the mouth of the shop."""
from lettering import *
from scipy.interpolate import PchipInterpolator
import lantern,shop
from scipy.ndimage import maximum_filter1d

def block(s):
    if 'indigo' in s.bank:return s.bank['indigo']
    # Two plates in the same print. Woven slub and the discharge dye's
    # broken edges live in cloth coordinates, including while it parts.
    texture=[]
    for i in range(3):
        page,c=sheet(1776,1536,1.66)
        if i==0:
            type_on(c,'I stayed',951,561,347,700,W,track=-.028,grade=75.,slant=-.051)
            type_on(c,'for the',944,931,306,700,W,track=-.029,grade=61.,slant=-.051)
        if i==1:
            # The same mark as on the little red lantern, in rice-paste resist.
            cx=454;cy=777
            disk(c,cx,cy,293,W,stroke=11.2)
            disk(c,cx,cy,267,W,stroke=3.1)
            for x in (380,452,524):
                path(c,[(x-5,736),(x+31,692,x-38,655,x+5,596)],15.,i=W)
            path(c,[(251,776),(656,776),(634,947,279,940,251,776)],i=W,closed=True)
            rr(c,371,931,161,19,7,W)
        if i==2:
            # An off-register ochre band along the lower edge.
            for j in range(2):
                rr(c,0.,1317.+j*23.,1776.,8. if j==0 else 4.,2.,W)
            for j in range(27):
                x=j*70.-32.
                path(c,[(x,1320),(x+18.,1283.,x+52.,1283.,x+70.,1320)],5.4,i=W)
        texture.append(inked(page)[:,:,0])
    stamp=s.texture(np.dstack(texture))
    s.bank['indigo']=stamp
    return stamp

@cache
def motion():
    p=a([
        [8.52,-108.,-99.,540.,866.,1569.,-1.,-5.,-4.,28.],
        [8.84,-191.,-193.,605.,732.,1580.,0.,-7.,-7.,28.],
        [8.995,-471.,-239.,605.,707.,1475.,1.,-4.,-7.,22.],
        [9.18,-641.,-234.,612.,1011.,1364.,2.,-3.,-4.,17.],
        [9.46,-638.,-212.,622.,1226.,1350.,4.,-3.,2.,14.],
        [9.78,-535.,-86.,601.,1476.,1380.,-3.,-.3,4.,14.],
        [10.126,-262.,-26.,595.,1819.,1399.,-1.,3.,1.,12.],
        [10.49,-275.,-3.,604.,1836.,1451.,0.,4.,-.68,13.],
        [10.712,-311.,8.,611.,1842.,1457.,3.,4.,-1.,17.],
        [10.937,-74.,124.,530.,1415.,1301.,6.,2.,-4.,19.],
        [11.252,0.,32.,332.,1055.,1240.,6.,-5.,-2.,17.],
        [11.618,4.,-49.,114.,1377.,1395.,4.,-6.,4.7,18.],
        [11.91,-8.,-38.,107.,1443.,1415.,2.,-4.,2.,18.],
        [12.4,-20.,-22.,107.,1448.,1415.,1.,-2.,1.,18.],
    ])
    return PchipInterpolator(p[:,0],p[:,1:],axis=0)
def pose(t):
    if t>=12.4:return shop.settle(t)
    z=motion()(max(8.52,t)).tolist()
    return Eye(tuple(z[:3]),z[3],z[4],tuple(z[5:8]),z[8])
def cloth(s,t,right=False):
    # Rest lengths travel with the stitched edges. Integrating the fold
    # slope shortens the projected width as the gust bunches the curtain.
    side=1. if right else -1.
    px=(1776./1536.)
    coord=uv(192 if s.fine else 141,113 if s.fine else 83)
    u=coord[...,0];v0=coord[...,1]
    incoming=1.-ee(8.64,9.075,t)
    outer=u if right else 1.-u
    power=step(10.597+.073*right,11.538+.047*right,t)
    unroll=1.-step(9.183,9.826,t)
    edge=10.+16.*math.cos(3.92*t+.7*side)
    gust=math.sin(1.95*t+side)
    # A gust across the two free edges, then a shoulder-height opening.
    p=(u+.81*side)*9.44+v0*.74
    bend=.88*np.sin(t*2.39+v0*2.6)
    bend+=.37*np.sin(t*3.1-v0*1.83+u*1.91)
    corner=np.exp(-((outer-.04)*3.76)**2)
    inner=np.exp(-outer*9.51)
    pulse=.21+np.exp(-((t-9.16-.46*u)*4.41)**2)
    drag=(.56+.86*power)*np.sin(p*.51+t*2.32-v0*.97)
    pleat=np.sin(p*1.87+bend+.38*drag)*29.
    pleat+=np.sin(p*.713+side+t*1.59+.87*v0)*67.
    pleat+=np.sin(2.46*p+.28*bend+.25*drag+v0*1.53)*6.51
    pleat+=np.sin(p*4.86+bend*.44+v0*3.13)*2.46
    pleat*=.8+v0*.31+pulse*.26
    pleat+=46.*inner*(1.+power*1.58)*np.cos(t*2.+v0*2.)
    hem=np.exp(-((v0-.97)*25.)**2)
    pleat+=12.*hem*np.cos(u*8.288+v0*2.+t*3.)
    # The second line of type comes off a travelling roll.
    buckle=np.exp(-((v0-(.638-.118*u+.10*math.sin(3.1*t)))*9.71)**2)
    pleat+=38.*buckle*unroll
    pleat+=123.*power*corner*np.sin(v0*5.438-t*3.76+side*.4)
    dz=np.gradient(pleat,axis=1)
    pitch=1776./(coord.shape[1]-1)
    stepX=np.sqrt(np.maximum(pitch**2-dz*dz,.114*pitch**2))
    xf=np.cumsum(stepX,axis=1)
    xf-=xf[:,0,None] if right else xf[:,-1,None]
    gap=74.+side*(max(.0,edge)+.033*edge*v0)
    offset=side*(971.*power**1.81+762.*power*v0**1.5)
    offset+=43.*v0*math.sin(2.18*t+side*.49)+9.*v0*v0*gust
    offset+=side*154.*v0*corner*power
    travel=-3910.*incoming
    x=xf+gap+offset+travel
    y=-811.+v0*1536.
    y-=power*v0*v0*(351.+193.*corner)
    y-=68.*power*np.cos(5.58*u+t)*v0*v0
    y+=21.*np.sin(p*.73+v0*1.212-1.6*t)*v0
    z=612.+pleat
    z+=188.*power*v0**1.47-82.*inner*power
    z+=119.*power*corner
    if t<9.91 and not right:
        # A lifted bottom section unwraps out of sight of the camera,
        # then arrives at the same gravity-loaded state as the other half.
        start=.473+.026*np.sin(u*3.1)
        bend=(2.395-.324*u+.151*np.sin(u*4.616-t*8.331))*unroll
        crease=np.maximum(0.,v0-start)
        flap=1536.*crease
        z-=flap*np.sin(bend)
        y-=flap*(1.-np.cos(bend))
    vertices=np.stack((x,y,z),axis=-1)
    normals=unit(np.cross(np.gradient(vertices,axis=1),np.gradient(vertices,axis=0)))
    # Estimate the portion of the grazing source hidden by the upstream
    # fold. Integrate in cloth space so the falloff follows the creases.
    shadow=np.zeros_like(z)
    for span in (39.,95.,177.):
        n1=max(1,int(round(span/pitch)))
        fall=maximum_filter1d(z,size=n1*2+1,axis=1,origin=-n1)-z
        shadow+=np.clip(1.019*fall/span,0.,1.)/3.
    params=np.stack((np.full_like(u,12.),np.full_like(u,float(right)),shadow),axis=-1)
    s.add(vertices,normals,coord,(1.,1.,1.),params)
def expose(s,t,jitter=(0.,0.)):
    if t<8.64:
        lantern.expose(s,t,jitter)
        return
    cam=pose(t)
    if t<8.963:
        lantern.expose(s,t,jitter)
        s.cam=cam
    else:
        shop.restaurant(s,t,cam,jitter,rain=.17+.28*step(11.,11.7,t))
    if t<11.984:
        cloth(s,t,False)
        cloth(s,t,True)
        s.draw(textures=dict(art=block(s)),event=(0.,0.,0.,0.))
if __name__=='__main__':
    import argparse,time
    parser=argparse.ArgumentParser()
    parser.add_argument('times',nargs='*',type=float)
    parser.add_argument('--width',type=int,default=800)
    parser.add_argument('--label',default='awning')
    args=parser.parse_args()
    t0=time.monotonic();s=Stage(args.width)
    for t in args.times or [8.7,8.9,9.16,9.5,9.87,10.36,10.92,11.3,11.74]:
        guard.budget(D);s.frame();expose(s,t);s.resolve(1.)
        Image.fromarray(s.read()).save(D/'prev'/f'{args.label}-{t:g}.png')
        print(t,round(time.monotonic()-t0,2),flush=True)

