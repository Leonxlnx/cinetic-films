"""A moving rail poster. Every landscape, reflection, wing and structure is drawn here."""
from blocking import *
import express as X, voyage as V, harbor as H
import random as ran
from signature import crest
import math
BLUE='102E4B';REEF='296482';SHORE='D87A63';LIGHT='FFF4CF';VERMILION='F85631'
FOLD=2038
INK=2052
MATCH=2076
FULL=2088
TURN=2225
STOP=2250

def boardgrain():
    rng=np.random.default_rng(180)
    a=rng.standard_normal((1080,1920),dtype='f4')*16.2
    speck=rng.random((1080,1920),dtype='f4')
    a+=np.where(speck<.002,-66.,np.where(speck>.996,58.,0.)).astype('f4')
    # Fine, fixed ink grain. Precompute opposite light and dark specks so that a
    # native frame needs only one source-over pass instead of a full blend filter.
    arr=np.zeros((1080,1920,4),dtype='u1')
    arr[:,:,3]=np.clip(np.rint(np.abs(a)*.292),0,49).astype('u1')
    arr[:,:,:3]=np.where(a>0,arr[:,:,3],0)[:,:,None]
    return sk.Image.fromarray(arr,colorType=sk.ColorType.kBGRA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType,copy=True)
grain=cache(boardgrain)
def remnant(c):
    c.drawImage(grain(),0,0,sk.SamplingOptions(sk.FilterMode.kLinear))
@cache
def hill(s):
    rng=ran.Random(s)
    seq=[(-2000,610)]
    for j in range(145):
        u=-2000+j*34
        h=64*sin(u/201+3.06)+43*cos(u/107.2+.63)+16*cos(u/45.5)+rng.uniform(-13,10)
        seq.append((u,h))
        if rng.random()<.58:
            seq.append((u+10,h+rng.uniform(-7,1)))
            seq.append((u+15,h+rng.uniform(-17,-2)))
            seq.append((u+17,h-1))
    seq+=[(3010,700)]
    return poly(seq,True)
def ridge(c,x,y,k,clr,s):
    with save(c,x,y,k):
        # A local tree line changes scale at each headland.
        path(c,hill(s),clr)
def cloud(c,x,y,k,col0,a=.86):
    with save(c,x,y,k):
        p=[(-520,0),(-399,0,-330,-10,-281,-13),(-181,-22,-161,-24,-94,-29),
           (-31,-47,34,-53,113,-32),(185,-34,235,-14,264,-11),(490,-3),
           (263,-2),(78,6),(-181,2)]
        path(c,p,col0,0,a)
        line(c,-282,14,-92,14,col0,2,.52*a)
        line(c,-52,14,301,14,col0,1.8,.72*a)
        line(c,35,20,255,20,col0,3.8,.62*a)
@cache
def print_sky():
    s=sk.Surface(2176,782)
    c=s.getCanvas();c.translate(128,28)
    box(c,-129,-29,2179,785,grad(0,-95,0,689,['4B668C','94829E','DB907F','FFAE78','FFEDB7'],[0,.21,.45,.69,1]))
    x=1238.;y=310.
    glow(c,x,y,620,'FFD875',.39)
    circ(c,x,y,185.6,grad(0,115,0,485,['FFFDD4','FFF1AF','FFDF9F']))
    return s.makeImageSnapshot()
@cache
def print_water():
    s=sk.Surface(1920,476)
    c=s.getCanvas();c.translate(0,-604)
    box(c,0,604,1920,496,grad(0,591,0,1080,['C69277','D69570','45818A','286580','163F61'],[0,.21,.49,.79,1]))
    return s.makeImageSnapshot()
def sky(c,f):
    drift=f-2148
    # Deep upper pigment, a narrow warm horizon and lateral sky slivers.
    x=1238.-drift*.51;y=310+drift*.069
    c.drawImage(print_sky(),x-1366,y-338,sk.SamplingOptions(sk.FilterMode.kLinear))
    with save(c):
        q=sk.Path();q.addCircle(x,y,185.64)
        c.clipPath(q,doAntiAlias=True)
        for i in range(4):
            h=y+62+25*i+3.4*cos(.012*f)
            box(c,x-201,h,447,2.1+i*3.1,'FFB36B',a=.42+.033*i)
    pc='FFD3A6'
    for a,b,s,o in [(219,101,.66,.42),(671,165,.35,.37),(1700,79,.62,.41),
                    (931,334,.46,.74),(224,298,1.13,.77),(1821,271,.98,.79),
                    (1312,408,.86,.61)]:
        cloud(c,a-drift*(.31+.8*s),b,s,pc,o)
    # Layered distant headlands move at less than a tenth of rail speed.
    ridge(c,195.-drift*.8,435,1.13,'CD7772',22)
    ridge(c,79.-drift*1.41,500,.87,'AB626D',25)
    ridge(c,551.-drift*1.61,573,.74,'795C70',31)
    c.drawImage(print_water(),0,604,sk.SamplingOptions(sk.FilterMode.kLinear))

@cache
def townmask():
    rng=ran.Random(311)
    rec=sk.PictureRecorder();c=rec.beginRecording(sk.Rect.MakeXYWH(-1050,-470,4300,650))
    for j in range(2):
        x=-991
        while x<3100:
            w=rng.uniform(21,62)
            phase=sin(x*.004+.6)*.5+.5
            z=(phase*131+21)*(1-.52*j)+rng.uniform(14,86-35*j)
            y=j*22
            fill=rng.choice(['8B5C68','995F67','B06B67','755768','7B5D6A'] if j==0 else
                            ['574965','5E506D','584965','62516B','69526C'])
            box(c,x,y-z,w,z+2,fill)
            if rng.random()<.51:
                path(c,[(x-2,y-z),(x+w*.31,y-z-rng.uniform(9,24)),(x+w+3,y-z)],'704B5D' if j==0 else '474458')
                box(c,x+w*.67,y-z-18,w*.12,21,fill)
            else:
                box(c,x+w*.18,y-z-12,w*.39,13,fill)
                if z>161:line(c,x+w*.3,y-z-13,x+w*.3,y-z-42,fill,2)
            edge=7+w*.08
            for i in range(4,round(z-6),13):
                if rng.random()<.47:continue
                for a in range(5,round(w-5),10):
                    if rng.random()<.36:box(c,x+a,y-z+i,4,6,rng.choice(['F1A36E','FFD383','F99B68']),a=.75)
            line(c,x+w-.9,y-z,x+w-.9,y,'FEB27A',1.8,.54)
            x+=w-rng.uniform(.5,2.1)
    box(c,-1024,11,4100,19,'514A62')
    return rec.finishRecordingAsPicture()
@cache
def print_town():
    s=sk.Surface(3840,576);c=s.getCanvas();c.clear(0);c.scale(1.5,1.5);c.translate(320,335)
    c.drawPicture(townmask())
    return s.makeImageSnapshot()
def middle_distance(c,f):
    drift=f-2148
    c.drawImageRect(print_town(),R(-320-drift*2.35,272,2560,384),sk.SamplingOptions(sk.FilterMode.kLinear))
    # Distant pylons and a suspension deck stay behind the rail.
    with save(c,-drift*3.21,615):
        for x in (-346,323,992,1661,2330):
            if x>1930 or x<0:continue
            u=x+667
            path(c,[(x,0),(x,-228),(x+18,-228),(x+35,0)],'544761')
            line(c,x+3,-226,x+5,-242,'544761',2.4)
            box(c,x-6,-211,32,14,'544761')
            path(c,[(x,-212),(x+307,111,u,-212)],'544761',2.5)
            path(c,[(x-667,-212),(x-370,111,x,-212)],'544761',1.79)
            for i in range(1,21):
                p=i/21
                y=-212+2*(1-p)*p*323
                line(c,x+667*p,y,x+667*p,-24,'544761',1.31)
        box(c,-825,-31,3600,8,'544761')
@cache
def glitter():
    rng=ran.Random(911)
    return [(rng.random(),rng.random(),rng.random(),rng.random()) for j in range(401)]
@cache
def wake_ink(color,h,a):
    return paint(color,a/128,h/12)
def wavelets(c,f):
    drift=f-2148.
    # Reflected sun and moving ripples have different speeds.
    x=1238.-drift*.51
    streak=poly([(x-158,637),(x+131,637),(x+318,1090),(x-292,1090)],True)
    path(c,streak,grad(0,611,0,1080,[('FFC677',.74),('F39856',.43),('E68A53',.07)]))
    for j,(s,p,r,u) in enumerate(glitter()):
        y=647+p*444+sin(f*.021+10*s)*1.44
        w=3.+75*r*p
        h=1.+3*r*p
        if j<156:
            q=x+(s-.5)*(126.+359*p)+18*sin(r*16+f*.017)
            color='FFE795' if r>.43 else 'FFA25E'
            a=.21+.44*u+.19*cos(s*35+f*.11)
        else:
            q=((2110*s-drift*(2.18+p*4.5))%2140)-110
            color='6AABAD' if r>.43 else '0D405E'
            a=.17+.41*u+.09*cos(s*39+f*.1)
        c.drawLine(q,y,q+w,y+.28,wake_ink(color,round(h*12),round(128*a)))
def swifts(c,f):
    drift=f-2148
    def gull(x,y,s,r,a):
        with save(c,x,y,s,r):
            b=sin(.192*f+a)*6.7
            path(c,[(-44,-11-b),(-22,-9,-11,-7,0,2),(21,-15+b,37,-12+b,52,-7+b),
                    (26,-8+b,18,-5+b,0,8),(-17,-4,-27,-7,-44,-11-b)],'36384E')
            path(c,[(-2,1),(4,-4),(9,-3),(3,2)],'393B50')
    for x,y,z,phi in [(690,198,.56,1),(595,262,.73,3),(811,219,.48,6),(730,276,.38,4),
                    (1344,201,.33,1.4),(1378,218,.31,3.7)]:
        j=(f-2100)*.021+phi
        gull(x-drift*(1.18+z*2.5),y+9*cos(j),z,6.4*sin(j),phi)

def boat(c,x,y,k,shade=False):
    with save(c,x,y,k):
        line(c,-111,3,118,3,'4B4A5E',5,.58)
        line(c,-93,9,83,9,'426477',3,.63)
        path(c,[(-92,-26),(112,-26),(91,-3,58,1),(-67,1)],'163F55')
        path(c,[(-93,-26),(111,-26),(101,-18),(-85,-18)],'F1B168')
        line(c,0,-16,0,-218,'314B5F',4.2)
        path(c,[(-5,-204),(-11,-68,-89,-34),(-4,-34)],'FFF2CD' if not shade else '294B62')
        path(c,[(6,-188),(11,-91,64,-50,89,-34),(5,-34)],'E96342' if not shade else '315977')
        line(c,-5,-203,-89,-34,'FFE3A0' if not shade else '2F4F65',1.5)
        line(c,6,-188,86,-34,'F9744C' if not shade else '2C4B62',1.5)
        for i in range(5):
            box(c,-48+i*16,-19,8,7,'FBDA92',2)
        path(c,[(0,-218),(26,-211),(1,-205)],'E85230')
def beacon(c,x,y,k=1):
    with save(c,x,y,k):
        path(c,[(-95,8),(-49,-14),(81,-16),(112,3),(173,27),(-130,27)],'16384D')
        box(c,-54,-23,108,19,'22415A')
        # The same tapered lighthouse, reprinted in five bands.
        for j in range(5):
            u=-23-j*48;w=40-j*3.9
            p=[(-w,u),(w,u),(w-4,u-49),(-w+4,u-49)]
            path(c,p,'F7DFC1' if j%2==0 else 'EF5737')
            path(c,[(-w,u),(-w*.1,u),(-w*.16,u-49),(-w+4,u-49)],'173651',0,.64)
            if j%2==0:
                box(c,5,u-29,6,14,'2D3850',3)
        box(c,-34,-278,68,16,'1D3450')
        line(c,-34,-296,34,-296,'1D3450',3.3)
        for i in range(-3,4):line(c,i*11,-296,i*11,-274,'1D3450',2.6)
        box(c,-20,-313,40,44,'FFD460',5)
        for i in range(-1,2):line(c,i*19,-316,i*19,-272,'364155',3.6)
        path(c,[(-31,-313),(0,-347),(31,-313)],'FC5631')
        line(c,0,-346,0,-365,'162E4B',4.3)
        circ(c,2,-295,8.7,'FFF4C7')
        glow(c,2,-295,81,'FFD16A',.28)
        for i in range(12):
            q=14+6*sin(3*i)
            line(c,-q,34+i*6,q+sin(i*4.13)*31,34+i*6,'162C43',4.86,.68-i*.026)

def rail_pose(f):
    v=V.shot(f)
    d=V.distance(f)
    pos=H.project(v,(*H.where(d,2.87)[:2],15.69))
    u,w,_=H.axes(v);s=1920/v.span
    angle=math.degrees(math.atan2(-w[0],u[0]))
    k=(H.WHEELBASE/X.PITCH)*math.hypot(u[0],w[0])*s
    return *pos,k,angle
@cache
def basis():
    p=rail_pose(MATCH);q=rail_pose(MATCH-.5)
    return p,tuple((a-b)*2 for a,b in zip(p,q))
def rolling(f):
    if f<MATCH:return rail_pose(f)
    (x,y,k,a),(dx,dy,dk,da)=basis()
    x=glide(f,[(MATCH,x,dx),(2083,x+10),(2141,847),(2212,1064,6.86),(2261,1541,12.4)])
    y=glide(f,[(MATCH,y,dy),(2128,612,.44),(2208,649,.37),(2261,661,.21)])
    k=glide(f,[(MATCH,k,dk),(2185,.306,.00068),(2261,.366,.0011)])
    a=glide(f,[(MATCH,a,da),(2203,0),(2261,0)])
    return x,y,k,a
def arch(c,x,y,w,h):
    with save(c,x,y,w/300):
        h=h*300/w
        box(c,0,0,300,49,'CF754C')
        box(c,1,7,299,14,'F5BE75')
        for d in [0,1]:
            with save(c,16*(1-d),5*(1-d)):
                fill=grad(0,0,0,h,['233D60','212F4E']) if d==0 else grad(0,0,0,h,['D48960','A24F43','544862'])
                p=[(-1,28),(301,28),(301,h),(268,h),(268,155),(268,17,31,17,31,155),(31,h),(-1,h)]
                path(c,p,fill)
        path(c,[(26,h-13),(26,154),(26,9,274,9,274,154),(274,h-13)],'FCA66D',5.11,.8)
        line(c,7,36,7,h-14,'FFBC7C',2.7,.76)
        box(c,-30,37,60,8,'F5A561')
        box(c,-31,h-22,62,20,'754146',1.8)
        box(c,-35,h-7,71,7,'544059',1)
        for j in range(4):
            line(c,-37+j*4,h+6+j*5,36+j*3,h+6+j*5,'28344F',2.17,.92-j*.21)
@cache
def spans():
    # Adjacent arches share the same dimensions, including the near stone lip.
    s=sk.Surface(640,448);c=s.getCanvas();c.clear(0);c.scale(1.6,1.6);c.translate(52,4)
    arch(c,0,0,291.47,236)
    return s.makeImageSnapshot()
def viaduct(c,f):
    cx,y,k,a=rolling(f)
    slip=(f-2090)*11.74+.013*(f-2148)**2
    w=291.47
    dy=144*k
    with save(c,cx,y,angle=a):
        c.translate(-cx,0)
        # Repeated spans are truly translated, without a drifting texture.
        x0=-slip%w
        for i in range(-2,9):
            x=x0+i*w
            c.drawImageRect(spans(),R(x-52,dy+20,400,280),sk.SamplingOptions(sk.FilterMode.kLinear))
        box(c,-520,dy+2,3060,28,'473953')
        box(c,-520,dy+5,3060,8,'FB8F56')
        box(c,-520,dy-1,3060,6,'132639')
        sleeper=w/12.
        for n in range(-3,84):
            x=(-slip)%sleeper+n*sleeper
            line(c,x,dy+6,x+6,dy+16,'653849',4)
        # Copper catenary. The train moves past at an independent speed.
        for i in range(-2,6):
            x=-slip%(w*2)+i*(w*2)
            line(c,x,dy+3,x,-218*k-44,'4A3F51',5.25)
            line(c,x+1.6,-71,x+1.6,dy-1,'FFB27C',1.48)
            line(c,x-13,-209*k-37,x+29,-209*k-37,'443849',3)
            path(c,[(x,-196*k-28),(x+w,-196*k+21,x+2*w,-196*k-28)],'463949',1.76)
        X.train(c,cx+k*(501+X.PITCH),0,k,(f-2056)/60.,'Harbor',True)
        box(c,-440,dy+7,2830,2.3,'FFF2C4',a=.89)
        for i in range(-1,61):
            x=-(slip%36)+i*36
            line(c,x,dy+8,x,dy-13,'233549',1.99)
        line(c,-400,dy-12,2390,dy-12,'223747',2.63)

def poster(c,f):
    sky(c,f);middle_distance(c,f);wavelets(c,f);swifts(c,f)
    dt=f-2148
    # Boats behind the arch move with a slower parallax than the foreground.
    for x,y,z in [(1077,791,.5),(582,800,.31),(1632,793,.26)]:
        boat(c,x-dt*3.4,y+2.02*sin(f*.063),z)
    viaduct(c,f)
    beacon(c,1230-16.42*(f-2096),994,1.47)
    boat(c,1365-dt*17.25,1034+3.55*cos(f*.086),1.54)
    boat(c,2016-dt*20.,1051+2.83*sin(f*.069),.89,True)
    remnant(c)

def sails(f):
    view=V.shot(f);t=(f-1683)/60
    x,y,z,r,s,sail=H.sail_traffic(t)[0]
    def local(q):
        u,v,w=q
        return H.project(view,(x+s*(u*cos(r)-v*sin(r)),y+s*(u*sin(r)+v*cos(r)),z+s*w))
    a=local((.05,.1,15.1));b=local((.02,.1,3.05));t0=local((-4.65,.1,3.11))
    c=local((.43,.1,13.7));d=local((.35,.07,3.02));t1=local((5.4,.12,2.8))
    # A gust catches the paper. Keep the two blades tethered to one mast.
    p=(f-FOLD)/(FULL-FOLD)
    def launch(q,h,v):
        return q[0]+glide(p,h),q[1]+glide(p,v)
    h=[(0,0),(.18,8,124),(.43,174,1244),(.77,1062,2720),(1,1740,2100)]
    up=[(0,0),(.33,-260,-2570),(.56,-1114,-4310),(1,-2800,-2570)]
    low=[(0,0),(.38,81,418),(.78,407,570),(1,510)]
    a0=launch(a,h,up);b0=launch(b,h,low)
    c0=launch(c,h,up);d0=launch(d,h,low)
    l0=launch(t0,[(0,0),(.24,-178,-1840),(.55,-1240,-5350),(1,-5870,-7910)],low)
    r0=launch(t1,[(0,0),(.28,258,1987),(.6,1496,4180),(1,3304,2891)],low)
    return a0,b0,l0,c0,d0,r0
def handover(c,f,mini,background=True,plate=None):
    if f>=FULL:poster(c,f);return
    if background:V.scene(c,f,mini)
    if f<FOLD:return
    a,b,l,d,e,r=sails(f)
    q=sm(f,FOLD,FOLD+15)
    p=poly([a,b,l],True)
    path(c,p,'FFF7E4',0,q)
    path(c,[d,e,r],grad(*d,*r,['FF8B54','FF562D']),0,q)
    # Webbing at the stay of the near vermilion sail.
    with save(c):
        c.clipPath(poly([d,e,r],True),doAntiAlias=True)
        m0=inter(d,e,.47);b0=inter(e,r,.45)
        path(c,[d,m0,b0,r],'F78E4A',0,.22*q)
        for u in [.12,.35,.62,.85]:
            line(c,*inter(d,e,u),*inter(d,r,u**.89),'FFDF8D',1.8*q,.63*q)
        line(c,*d,*r,'FFD799',13.5*q,.84*q)
        line(c,*d,*e,'FFE6AC',9*q,.94*q)
    if f>INK:
        with save(c):
            c.clipPath(p,doAntiAlias=True)
            amount=sm(f,INK,INK+11)
            if plate is None:
                with layer(c,amount):poster(c,f)
            else:plate(c,amount)
    m1=inter(a,b,.2)
    if f<FULL-5:
        line(c,*m1,*l,'FFE8CC',3*q,.34*q*(1-sm(f,INK-4,INK+4)))
        path(c,[a,b,l],'FAD4AB',1.2*q,.82*q)

def sheets():
    for f in [2051,2063,2073,2086,2088,2176,2240]:
        print(f,rolling(f),sails(min(FULL,f))[:3])
    print('match',basis())
    if 'story' in sys.argv:
        m=H.Miniature(816,1.20,1792)
        try:
            contact([(f,lambda c,f:handover(c,f,m)) for f in [2043,2059,2065,2072,2083,2100,2146,2185,2222]],'sails',480)
        finally:m.close()
    if 'hero' in sys.argv:
        still(lambda c:poster(c,2148),'print')
if __name__=='__main__':sheets()

