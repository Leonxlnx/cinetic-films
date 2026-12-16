"""Response of the signet to pointer, keyboard pressure and simulated contact."""
from phrases import *
def ringthrough(source,root=72.,length=.354,hard=.6,width=.21,opposite=.0):
    """Excite independent gently dispersive modes with a measured contact."""
    mono=as_mono(source.data)
    group=Layers()
    modes=[(1.,.51,.85),(.5,.46,.54),(1.498,.77,.94),(2.016,.46,.79),
           (2.961,.29,.45),(4.516,.34,.34),(6.122,.18,.19),(8.348,.15,.25)]
    for j,(freq,amp,age) in enumerate(modes):
        t=clock(sec(length*age))
        base=hz(root)*freq
        phase=TAU*base*(t+opposite*.024*(1.-np.exp(-t/.024)))
        y=np.sin(phase)*np.exp(-6.3*t/(length*age))
        response=fftconvolve(mono,y.astype('f4')).astype('f4')
        z=unit(response,1.)
        w=amp*(1.+j*hard*.137)
        group.add(Sound(z,source.anchor),w,.0,width*cos((j+2)*2.399963),units='gain')
    finished=group.print()
    return Sound(finished.data,finished.anchor,source.source+('excited overtones',))
def mouse_resonance(root,flat=.739,bright=.65,length=.306,bend=.0):
    strike=mic('mouse',242,flat,length=.044,lo=135.,hi=17310.)
    return ringthrough(strike,root,length,bright,.387,bend)
def airthin(start,end,at=.48,source=4675,weight=.57,hi=6910.,shred=.18):
    """A short correlated movement. Remove the bright edge on the distant side."""
    sound=velvet('silk',source,end-start,weight,at,.39,False,233.,hi,2.4)
    t=np.arange(sound.length)/sound.length
    bright=band(sound.data,hi*.33,hi)
    y=sound.data-bright*shred*(1.-easing(t,at-.25,at+.24))
    return sound.reshape(y.astype('f4')).normal()
def fine_edges(k,ms,duration=.476,number=11,velocity=.653,speed=.0,
               seed=2,pan=.57,curve=.42,tilt=.0,center=.5):
    """Open the pitch and pan of many short grains from a single real recording."""
    rng=np.random.default_rng(seed)
    sound=Layers()
    step=duration/number
    for i in range(number):
        phases=(i+.33)/number
        envelope=(np.sin(pi*phases)**curve)
        n=velocity*(1.+speed*(2.*phases-1.))*rng.uniform(.787,1.271)
        gust=min(.146,max(.036,step*rng.uniform(1.47,2.56)))
        t=(phases-center)*duration+step*rng.uniform(-.347,.347)
        x=pan*(phases*2.-1.+rng.uniform(-.46,.46))
        hit=ms[i%len(ms)]
        chunk=mic(k,hit,n,gust,.006,lo=187.,hi=14220.,roll=gust*.63)
        chunk=chunk.reshape(trim(chunk.data,.005+gust*.04,gust*.74)).normal()
        gain=envelope*rng.uniform(.39,1.)*(1.+tilt*(2.*phases-1.))
        sound.add(chunk,gain,t,x,'gain')
    return sound.print(clip=.3)
def pleat(root=77.,p=.16,deep=.0):
    a=Layers()
    rate=(1.-deep*.314)
    contact=mic('palm',12734,1.384*rate,.049,lo=131.,hi=4120.)
    touch=mic('mouse',242,.58*rate,.057,lo=1788.,hi=14873.)
    tap=mic('paper',8344,1.42,.049,lo=451.,hi=12630.)
    a.add(contact,-1.74,.0,p*.52)
    a.add(touch,-6.9,.004,p+.04)
    a.add(tap,-8.7,.007,p-.077)
    a.add(ringthrough(touch,root-12.,.257,1.21,.497,.08),-9.2,.001)
    a.add(chimes(root+19.,1476,.217,.83,-.008),-12.31,.012,p)
    a.add(soft_hit(root-24.,.086,.16),-9.5,.006,p*.37)
    return scatter(a.print(clip=.817),0,-17.)
def crackle(freq=71.,p=.0,length=.56,tone=.6):
    flick=Layers()
    f=freq
    main=mouse_resonance(f,.79,.84,length*.82,.061)
    # The reflected click and the high glint each cross the original stereo handoff.
    flick.add(main,-2.61,.0)
    flick.add(main.reversed(),-9.,-.002)
    flick.add(chimes(f+24.,769,length*.413,.94,.045),-7.12,.011,p+.22)
    flick.add(chimes(f+31.,1179,length*.527,.19,.018),-12.,.044,p-.12)
    flick.add(mic('paper',21324,1.31,.039,lo=2390.,hi=19249.),-3.1,.0,p-.048)
    flick.add(mic('mouse',242,.81,.05,lo=1086.,hi=16307.),-1.71,.003,p-.036)
    flick.add(soft_hit(f-19.,.131,.22),-10.9,.004,p+.02)
    return scatter(flick.print(clip=.74),1,-16.3)
def responsive(v=0,p=.131):
    y=Layers()
    if v==0:
        y.add(airthin(.0,.384,.51,6575,.422,8543.),-14.,-.036,(-.136,p,.329))
        y.add(pleat(72.,p),-.51,.0)
        y.add(chimes(96.,1476,.247,.972,-.019),-12.,.034,-.22)
        y.add(chimes(89.,769,.384,.73,-.037),-14.4,.123,.36)
        y.add(velvet('paper',2697,.179,.324,.61,.41,True,880.,9654.),-17.7,.061,(-.32,.29))
    elif v==1:
        y.add(velvet('silk',5900,.561,.337,.46,.572,True,231.,4738.),-15.1,.047,(.51,-.14))
        y.add(crackle(77.,p,.379),.0,.0)
        y.add(fine_edges('chime',[1476,769,1179],.484,9,.315,-.378,12),-18.6,.24)
        y.add(mic('palm',1817,.738,.084,lo=124.,hi=2072.),-4.1,.004,.07)
    elif v==2:
        y.add(airthin(.0,.286,.48,3570,.631,9290.),-12.6,.012,(.14,p,.467))
        y.add(pleat(77.,p,.684),-.2,.0)
        y.add(fine_edges('paper',[13655,23675,2697],.386,7,.586,.187,6),-10.8,.162)
        y.add(mouse_resonance(72.,.718,.87,.61,-.056),-12.,.051)
        y.add(chimes(89.,769,.437,.46,-.08),-18.,.077,.38)
    return scatter(y.print(clip=.713),1,-15.)
def tablet(v=0,p=.116):
    beat=Layers()
    ms=[12734,12932,10078][v]
    beat.add(palm(ms,1.344,.055),.0,.0,p)
    beat.add(mic('paper',9319,1.437,.042,lo=2400.,hi=12270.),-8.6,.002,p-.063)
    beat.add(keycap(12654,1.583,.037),-9.2,.005,p+.113)
    if v==0:beat.add(note_cloud(72.,.174,.221,.039,.0011,9,.29,.004),-8.48,.008,.0)
    if v==1:beat.add(mouse_resonance(77.,.973,.74,.212,.064),-7.42,.0)
    if v==2:beat.add(plip(72.,.256,.026),-8.4,.008,p*.36)
    return scatter(beat.print(clip=1.328),0,-18.)
def aircross(v=0):
    y=Layers()
    if v==0:
        y.add(airthin(.0,.48,.65,4675,.394,4118.),-6.,-.007,(-.641,.372))
        y.add(velvet('paper',13655,.246,.428,.52,.56,True,334.,9331.),-2.2,-.012,(.34,-.16))
        y.add(mic('mouse',97,.769,.079,lo=1609.,hi=13683.),-.7,.0,.093)
        y.add(palm(6222,.613,.091),.0,.011,.029)
    if v==1:
        y.add(velvet('silk',5969,.538,.271,.59,-.518,False,170.,4028.,1.43),-4.37,-.037,(.27,-.223))
        y.add(velvet('silk',7197,.362,.544,.43,.211,True,727.,11472.),-6.1,.044,(-.28,.25))
        y.add(soft_hit(51.,.154,.884),-.47,.0,-.077)
        y.add(chimes(84.,1179,.251,.21,.062).reversed(),-9.22,-.019,.06)
    if v==2:
        y.add(airthin(.0,.301,.591,1493,.844,10276.),-7.6,-.032,(-.389,.422))
        y.add(fine_edges('paper',[13655,2697,3694],.269,9,.58,.48,4),-.32,-.022)
        y.add(soft_hit(53.,.114,.696),-4.,.009,.088)
        y.add(palm(12734,1.083,.062),-4.04,.002,.071)
    return scatter(y.print(clip=.72),1,-18.)
def keys_dry(n=0):
    lists=[
        [(431,6214,1.07,-1.2),(434,1549,.92,-5.684),(438,6937,1.11,-2.53),
         (442,12654,.967,-1.14),(446,17056,1.246,-5.73),(449,21530,.894,-2.61),
         (454,1086,.871,-4.31),(459,19555,1.187,-2.71),(462,2275,.813,-4.32),
         (465,6214,1.12,-6.31),(467,12654,1.043,-1.62)],
        [(549,6937,1.141,-.94),(552,17056,.877,-5.07),(555,6214,1.013,-2.29),
         (558,12654,.783,-4.73),(561,21530,1.196,-2.86),(564,22894,.913,-3.36)],
        [(1457,1086,1.044,-1.57),(1459,19555,.88,-4.43),(1463,1408,.783,-.62),
         (1467,22894,1.143,-3.24),(1471,6214,.839,-2.37),(1475,6937,1.03,-4.27),
         (1479,17056,.931,-1.09)]]
    group=Layers()
    rows=lists[n]
    for i,(f,ms,r,d) in enumerate(rows):
        s=(f-rows[0][0])/60.
        p=((-.28,.21),(-.241,.04),(-.137,.118))[n]
        p=p[0]+(p[1]-p[0])*i/(len(rows)-1.)
        glint=keycap(ms,r,.062+.014*(i%2),.73)
        group.add(glint,d,s,p)
        if i%3==0:
            group.add(mic('keys',1086,r*.798,.033,lo=1278.,hi=9740.),d-9.8,s+.027,p-.058)
    return scatter(group.print(clip=.981),0,-18.)
def fingertip(press,rate=1.,length=.067,warmth=.76):
    real=mic('keys',press,rate,length,lo=201.,hi=11440.,overdrive=1.43)
    raw=real.data
    low=band(raw,254.,2867.,order=2)
    mid=band(raw,710.,3660.,order=2)
    bottom=band(raw,307.,974.,order=2)
    sharp=band(raw,2974.,7103.,order=2)
    y=.34*raw+(.26+.81*warmth)*low+.379*mid+.531*bottom+sharp*.223
    z=unit(y,1.08)
    return real.reshape(unit(np.tanh(z),1.))
def pressure_phrase():
    """Three separate actions under the comparatively busy second theme.
    Keep the laptop's lower body and let the record have the brighter clicks.
    """
    group=Layers()
    row=[
      (0,6832,1.023,-.46),(2,6937,1.143,-4.67),
      (6,7351,1.094,-.83),(10,7501,1.194,-6.3),
      (14,11890,.883,-.38),(18,12027,.993,-3.89),(22,12654,1.041,-1.73)]
    for i,(frame,ms,rate,db0) in enumerate(row):
        t=frame/60.
        p=-.132+.228*i/(len(row)-1)
        tap=fingertip(ms,rate,.093 if i%2==0 else .058,.78)
        group.add(tap,db0,t,p)
        if i%2==0:
            body=palm([12932,12734,9149,1817][(i//2)%4],1.61,.043)
            group.add(body,db0-10.67,t+.00073,p*.65)
    return scatter(group.print(clip=.96),0,-20.)
if __name__=='__main__':
    demo_set('quiet-a',[responsive(i)for i in range(3)]+[tablet(i)for i in range(3)],.249)
    demo_set('quiet-b',[aircross(i)for i in range(3)]+[keys_dry(i)for i in range(3)],.394)
    demo_set('quiet-c',[pleat(72.),pleat(77.),crackle(77.),crackle(65.),mouse_resonance(84.,.669,1.143,.641,.163)],.468)
