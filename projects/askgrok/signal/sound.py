"""Signal. Picture-led stereo design. Drive all contacts from the 48,000 Hz master clock."""
from studio import A,Q,P,D,J,guard
import sys,math,shutil,json
sys.path.insert(0,str(Q))
import numpy as np
from scipy import signal
import soundfile as sf
from functools import lru_cache as memo
from transients import Sound,freq,nudge,overtone,move_key,press_field,sample,echo,layers,norm_pan,gain,band,noise,put,trim_env,ease,unit
R=48000
T=800
N=45*R
assert R/60==T
ASH=Q/'audition'
bed=ASH/'second-music.wav'

def read(file):
    x,r=sf.read(file,dtype='float32',always_2d=True)
    if r!=R:x=signal.resample_poly(x,R,r,axis=0)
    if x.shape[1]==1:x=x.repeat(2,axis=1)
    return x
atmos=A/'whoosh10.wav'
if not atmos.exists():shutil.copyfile(J/'raycast/sounds/bsb1798.wav',atmos)
@memo(8)
def sail(v=0):
    x=read(atmos if v==0 else A/'whoosh3.wav')
    t0=int(np.argmax(np.sum(np.abs(x),axis=1)))
    return Sound.of(x,t0).taper(.009,.015)

def path(start,end,x=0):
    return np.arange(round(start*R),round(end*R))/R+x
def ring(midi,dt=.84,sheen=.64,fall=.158,crit=.0038,bend=.24,seed=12):
    """Felt striker exciting two plates a few cents apart."""
    t=path(0.,dt)
    q=np.random.default_rng(seed)
    y=np.zeros((len(t),2),'f')
    for j,(p,vol,life) in enumerate([(1.,1.,1.),(1.0027,.33,1.3),(2.004,.46,.58),(2.986,.3,.53),(4.959,.24,.31),(6.37,.19,.19),(10.85,.108,.13)]):
        a,b=q.random(2)*2.-1
        z=.013 if j<2 else .0054
        phase=2.*math.pi*freq(midi)*p*(t+z*bend*(1.-np.exp(-t/z)))
        modulator=1.9*sheen*np.sin(phase*2.03+a)*np.exp(-t/.015)
        w=np.sin(phase+modulator+.142*a)
        env=np.exp(-t/(fall*life))*np.minimum(1,t/crit)
        y+=(env*w*vol*(.29+sheen if j>1 else 1.))[:,None]*norm_pan(b*.49 if j else .0)[None,:]
    return Sound.of(y).taper(.00055,.024).to(0.)
def signalbend(a,b,pre=.24,tail=.32,lift=.46,rate=8.):
    # A glissando which travels in stereo at the apparent camera speed.
    t=path(-pre,tail)
    k=ease(t,-pre*.88,tail*.22)
    hz=freq(a+(b-a)*k)
    ph=np.cumsum(2*np.pi*hz/R)
    y=.89*np.sin(ph)*np.cos(2.*np.pi*t*rate)+.14*np.sin(ph*3.018+.52)+.23*np.sin(2.06*ph)
    env=(ease(t,-pre,0.)**1.8)*np.exp(-np.maximum(t,0.)/(tail*.21))
    y=(y*env)[:,None]*norm_pan(lift*(2*ease(t,-pre*.57,tail*.42)-1))
    return Sound.of(y,round(R*pre)).taper(.003,.018).to(0.)
def iridescent(seconds=.83,seed=1190,hp=390.,lp=9100.,rise=.002,tau=.128,spread=.55):
    t=path(.0,seconds)
    rng=np.random.default_rng(seed)
    x=rng.normal(size=(len(t),2)).astype('f')
    x=x-x.mean(axis=1,keepdims=True)*.11
    env=ease(t,0.,rise)*np.exp(-t/tau)
    x=x*spread+x.mean(axis=1,keepdims=True)*(1.-spread)
    return Sound.of(band(x,hp,lp,3)*env[:,None]).taper(.00025,.012).to(0.)
def chamber(z,g=-14.,length=.52,decay=.097,echo=.012,seed=1362):
    hiss=iridescent(length,seed,440.,10200.,echo*2.,decay,.96)
    yr=signal.fftconvolve(z.y,hiss.y,axes=0)
    wet=Sound.of(yr,z.attack).offset(echo).to(g)
    return layers(z,wet).taper(.0007,.008)
def low(p=51):
    return layers(nudge(freq(p),.218,.026,1.58),
        nudge(freq(p-12),.438,.019,1.05).level(-3.2).offset(.0017)).to(-.2)
def flick(i=0,rate=1.,s=1):
    return layers(move_key(i,rate*.84,9700).level(-1.5),
        press_field(i%2==1).speed(1.45*rate).offset(.0025).level(-2.2),
        nudge(920*rate,.049,.004,.39).level(-8.).pan(.12*s)).to(0.)
def rush(speed=.95,direction=1.,shade=.65,tone=0,reverse=False):
    a=sail(tone).speed(speed).band(110.,8200.).narrow(.61)
    if reverse:a=a.mirror()
    u=a.time
    y=a.y*norm_pan(np.tanh(u*speed*9.5)*.81*direction)
    x=Sound.of(y,a.attack).to(-1.2)
    b=sail(1-tone).speed(speed*(1.68 if not tone else .765)).narrow(.73)
    b=b.band(480.,12500.).pan(.239*direction).to(-9.4).offset(-.006)
    r=signalbend(68.-shade*11.,45.-shade*8.,.16/speed,.18/speed,direction*.58,.97*speed)
    return layers(x,b,r.to(-22.)).to(0.)
def breath(dt=.61,seed=139,move=1,pre=.29,tail=.085,center=3400.):
    a=iridescent(dt,seed=seed,hp=130.,lp=center*1.6,tau=1.61,spread=.58)
    t=a.time-pre
    win=np.where(t<0.,np.exp(-.5*(t/(pre*.357))**2),np.exp(-np.maximum(t,.0)/tail))
    low=band(a.y,122.,center*.28,2)
    high=band(a.y,center*.7,center*1.66,2)
    col=1.-np.exp(-.5*(t/.033)**2)
    w=low*(1.12+.31*col[:,None])+high*.216*(1.-.86*col[:,None])
    return Sound.of(w*win[:,None]*norm_pan(move*.8*np.sin(1.7*np.tanh(t*10.))),round(pre*R)).taper(.02,.047).to(0.)
def threads(midi=76,delay=.04,octave=12):
    a=ring(midi,.81,.26,.115,.0088,.015)
    b=ring(midi+7.,.74,.44,.155,.012,.007)
    c=ring(midi+octave,.83,.25,.13,.021,.0)
    return layers(a.to(-1.),b.pan(-.51).to(-3.9).offset(.012),c.pan(.54).to(-5.3).offset(delay)).to(0.)
def glint(midi=76,g=0,spoke=0):
    return layers(ring(midi,.53,.74,.134,.0019,.034,seed=11+spoke).to(-5.4),
           iridescent(.23,seed=135+spoke,hp=2500,lp=13900,tau=.019,rise=.0007).to(-2.5),
           flick(spoke,1.37).to(-6.5)).to(g)

class Recorder:
    def __init__(self,length=N):
        self.length=length
        self.mix=np.zeros((length,2),dtype='float32')
        self.contacts=[]
    def hit(self,f,action,sound,peak,pan=0):
        pos=round(f*T)
        sound=sound.pan(pan).to(peak)
        sound.place(self.mix,pos)
        self.contacts.append(dict(frame=f,action=action,sourcePeak=round(peak,1),pan=round(pan,2)))
def initial(r):
    h=r.hit
    # Camera takes the long edge of the mark. The bass moves from the viewer to the upper right.
    h(0,'The leading edge of the Bot mark catches the light',layers(low(40),rush(.67,.75,.66,1).to(-5.8),flick(4,.51).to(-3.)), -9.1)
    h(11,'The near edge passes the lens',rush(.82,-.86,.22,1),-13.6)
    h(6,'The camera clears the first plane',breath(.86,15,1,.088,.131,2150.),-17.8)
    h(21,'Light sweeps across the cutouts',layers(breath(.96,18,1,.345,.115,4011.),threads(76,.013).mirror().offset(.036).to(-8.1)),-13.7)
    h(26,'Glint on the rim',chamber(layers(threads(76,.032).to(-5.3),flick(17,1.18)), -9.,1.4,.28),-15.5,.35)
    h(31,'The mark settles',layers(low(52),rush(1.46,1.,.51,0,True).to(-6.7)), -14.)
    h(54,'The mark slides left',rush(1.47,-1.,.26,0).band(219,4987),-15.58)
    h(60,'Grok comes into focus',chamber(flick(12,1.02),-19.,.18,.023),-13.8,-.25)
    h(67,'Bot settles beside it',layers(flick(9,1.31),ring(83,.44,.28,.107,.002,.058).to(-13.4)),-13.68,.19)
    h(100,'The name folds back',rush(1.11,-.59,.77,0,True),-17.24,-.04)
    h(109,'The mark changes ink',layers(rush(1.51,.64,.27,1).to(-4.),flick(12,.64),low(52).to(-1.)),-10.65)
    h(116,'The top row arcs into view',chamber(breath(1.17,8,-.4,.31,.16,2870.),-12.,.81,.16),-14.4)
    h(126,'The lower row follows',rush(1.69,.55,.42,0),-17.36,.08)
    for j,t in enumerate([115,117,119,122,125,127,129,132]):
        h(t,'Profile pass %d'%(j+1),flick(8+j,.62+j*.058),-20.-3.*math.sin(j)**2,(-.76+j*.211))
    for j,t in enumerate([130,135,138,143]):
        s=layers(flick(6+3*j,1.26-.083*j).to(-1.),
                 ring((71,74,76,83)[j],.228,.32,.034,.002,.17,seed=163+j).to(-13.)).to(0.)
        h(t,'Profile highlight %d'%(j+1),s,(-20.,-21.,-17.,-19.)[j],(-.54,.23,-.27,.45)[j])
    h(144,'The second half of the title arrives',rush(2.45,.89,.24,1),-19.75)
    h(151,'The phrase resolves',chamber(layers(press_field(),ring(76,.47,.23,.09,.005,.028).to(-9.8),nudge(211.16,.128,.021,.78).to(-4.4)),-14.5),-12.31,.26)
    h(189,'The profiles peel away',breath(.693,5,-.88,.18,.087,2320.),-16.)
    h(195,'Three stay in the shot',rush(.908,-.8,.41,1),-16.04)
    h(203,'The three marks line up vertically',flick(3,1.09),-17.27,-.28)
    h(213,'Media Bot slides into position',layers(flick(9,.93),ring(83,.241,.331,.056,.003,.012).to(-14.)), -19.2,.09)
def cinder(length=.375,seed=423,pan=1,number=143):
    # Plucked individual grains. Speed follows the front of the pixel compression.
    out=np.zeros((round((length+.092)*R),2),'f')
    rng=np.random.default_rng(seed)
    t=np.arange(0,.042,1/R)
    for i in range(number):
        n=(i+rng.random())/number
        k=n**1.14
        span=np.exp(-t/rng.uniform(.0019,.0063))
        freq0=rng.uniform(1400.,5500.)*(.75+.29*n)
        v=np.sin(2*np.pi*freq0*t*(1.+.014*n)+rng.random())*.67+.38*rng.standard_normal(len(t))
        v*=span*np.minimum(1,t/.00051)
        pt=pan*.91*np.cos((1.-k)*np.pi)+rng.uniform(-.135,.135)
        w=(np.sin(n*np.pi)**.64)*rng.uniform(.26,.88)
        b=int(n*R*length)
        out[b:b+len(t)]+=(w*v)[:,None]*norm_pan(np.clip(pt,-1,1))[None,:]
    return Sound.of(out,round(length*R*.5)).taper(.001,.036).band(1100.,10100.).to(0.)
def keyphrase():
    t0=340
    x=np.zeros((round(.998*R),2),'f')
    # A small off-axis microphone. Irregular dwell and a single main strike per cluster.
    rng=np.random.default_rng(349)
    for j,f in enumerate((341.,342.5,344.5,347.,349.5,352.75,353.75,357.5,359.5,364.,366.25,368.5,370.5,371.5,377.5)):
        rate=rng.uniform(.927,1.219)
        note=move_key(3+j,rate,9500).level(-1.6)
        body=nudge(337.*rate,.057,.0035,1.7).to(-7.3)
        spring=move_key(19-j,1.56,5300.).offset(rng.uniform(.0072,.026)).to(-11.2)
        tap=layers(note,body,spring).pan(.62*((f-t0)/37.-.59))
        tap.to(-rng.uniform(.6,4.6)).place(x,round((f-t0)*T))
    return chamber(Sound.of(x),-20.7,.281,.056).to(.0)
def native(r):
    h=r.hit
    h(226,'The selected Bot comes forward',layers(low(52).level(-2.),breath(.42,49,.7,.198,.087,2540.).to(-6.3),press_field().speed(.72)),-11.8)
    h(231,'The grouped list comes into focus',layers(flick(13,.849),ring(69,.27,.25,.041,.0021,.21).to(-9.22)),-17.5,-.18)
    h(241,'The selection takes its full width',layers(recording(3022,.395,.016,.051,1.144,567.,6800.),bead(76.03,.026).to(-6.3)), -14.87,-.37)
    h(269,'Space opens on the right',layers(rush(.88,.81,.81,1,True),nudge(108.,.267,.034,1.58).to(-4.3)),-13.1)
    h(282,'Demo Day art clears the edge',layers(threads(71,.044,17).to(-6.7),flick(17,1.04),low(52).to(-3.2)), -14.5,.18)
    h(288,'The invitation question becomes sharp',nudge(503.4,.083,.012,1.033),-19.5,.14)
    h(322,'Move into the active field',layers(rush(1.17,-.41,.4).to(-2.),breath(.88,99,.63,.244,.079,2301.).to(-.3)), -14.65)
    h(340,'The insertion point',flick(3,1.31),-14.72,-.53)
    h(341,'The brief starts',keyphrase().offset(-1/60),-14.06)
    h(360,'Type across the line',layers(breath(1.26,191,1.,.32,.22,5200.),signalbend(50.,56.,.33,.68,.94,.33).to(-5.4)), -23.6)
    h(378,'Last keystroke',layers(press_field(True).speed(.93),nudge(428.,.095,.019,.78).to(-8.1)), -15.44,.257)
    h(406,'Focus on the up arrow',chamber(threads(76).mirror().offset(.0236).to(-.8),-17.5),-21.4,.54)
    h(413,'Send presses in',layers(press_field().speed(.73),nudge(253.,.097,.007,1.57).to(-6.4)), -11.2,.73)
    h(418,'The field clears',layers(press_field(True).speed(1.02),glint(83,-6.8,11)), -13.1,.72)
    h(428,'Reply moves into the transcript',layers(recording(1250,1.819,.116,.169,1.02,148.,5800.).to(-5.6),rush(1.66,1.,.22,0).to(-1.33)), -14.62)
    h(437,'The sent bubble fills the frame',layers(sail(1).mirror().speed(1.41).to(-.88),rush(1.18,-.97,.64,1).to(-1.6)), -15.97,.16)
    h(449,'One task at the center',layers(low(40).to(-.5),chamber(flick(11,.59),-14.1,.86,.104).to(-2.2),threads(76,.015).to(-8.7)), -10.21)

@memo(7)
def tape(key):
    return read(A/f'bsb{key:04d}.wav')
def recording(key,at,before,after,rate=1.,lo=120.,hi=13000.,start=.004,end=.016):
    q=tape(key)
    b=round(at*R)
    m=max(0,b-round(before*R))
    y=Sound.of(q[m:b+round(after*R)],b-m).taper(start,end)
    if rate!=1.:y=y.speed(rate)
    return y.band(lo,hi).to(0.)
def bead(midi=74.1,split=.094):
    # Two distinct water transients, pitched and clipped. The second catches the light.
    a=recording(1384,.1671,.013,.081,freq(midi)/957.,215.,5100.)
    b=recording(1384,.301,.035,.086,freq(midi+12.)/1839.,350.,6600.)
    return layers(a.to(-1.),b.offset(split).to(-9.2)).to(0.)
def instrument(k=0,rate=.72):
    seconds=[.0952,.611,1.008,1.479,1.906,2.335,2.753,3.187]
    return recording(1824,seconds[k%8],.021,.096,rate,560.,9600.).decay(.092).to(0.)
def silver(rate=.633,scale=.24):
    return recording(2084,.271,.071,.694,rate,2375.,13800.).decay(scale).to(0.)
def rollers(rate=1.6):
    # An accelerating winch provides a physical, stepped rhythm. It finishes at the lock.
    s=recording(901,1.326,1.131,.176,rate,226.,6650.,.057,.039)
    return s.mul((.241+.661*ease(s.time,-1.02/rate,-.03/rate))[:,None]).to(0.)
def follow(f,bot,num=0):
    # Stereo position and spectral change follow the actual projected center of mass for each bank of pixels.
    motion=np.fromfile(A/'stereo.flt',dtype='<f4',offset=12).reshape((-1,6,4))[:,bot]
    v=motion[:,0]/(1.-motion[:,2]/1536.)
    x=rush(.88+bot*.17,1-2*bot,.72,1 if bot==0 else 0).narrow(.41)
    z=layers(x.to(-3.),breath(1.11,424+bot,-.26,.352,.273,2401+1830*bot).to(-2.2))
    t=f+60*z.time
    space=np.arange(len(v))*.25+408
    pan=np.clip(np.interp(t,space,v)/683.,-.95,.95)
    zpos=np.interp(t,space,motion[:,2])
    life=ease(t,447.,463.)*ease(t,515.,486.)
    air=band(z.y,2000.,7800.)
    w=z.y+.86*air*ease(zpos[:,None],-820.,440.)
    field=w*norm_pan(.86*pan)*life[:,None]
    return Sound.of(field,z.attack).taper(.009,.051).to(0.)
def pathway(r):
    h=r.hit
    h(454,'The task breaks into tiny squares',layers(flick(4,1.26),instrument(3,.83).to(-3.2),silver(.604,.084).to(-6.3)), -14.1)
    h(463,'The squares shear left for Data Bot',follow(463,0),-16.05)
    h(474,'The right half turns towards Media Bot',follow(474,1),-13.24)
    h(470,'The banks fan open in stereo',cinder(.593,2453,.61,261).band(2200.,9400.),-22.6)
    h(493,'Data Bot comes into focus',layers(bead(74.04),low(50).to(-1.7),instrument(7,.47).to(-7.3)),-11.78,-.56)
    h(496,'Media Bot takes shape',layers(bead(81.0,.048),flick(9,1.51).to(-4.2)),-13.21,.52)
    h(505,'The two marks press into place',layers(nudge(freq(38),.276,.021,1.6),threads(74,.019).to(-10.2),rush(.772,-.17,.65,0,True).to(-6.6)),-10.65)
    h(511,'The soft shadows settle',chamber(breath(1.25,729,.36,.33,.204,4410.),-11.35,.9,.16),-16.2)
    h(529,'Data Bot label arrives',layers(instrument(3,.51).to(-4.1),flick(6,.77)), -18.7,-.66)
    h(532,'Media Bot label arrives',layers(instrument(6,.62).to(-3.1),flick(4,.98)), -19.3,.62)
    h(542,'The middle line extends',layers(rush(2.61,.71,.24),ring(69,.27,.15,.058,.004,.39).to(-6.1)), -15.96)
    h(557,'The two roles hold',chamber(press_field(True).speed(.84),-19.,.26,.037),-17.18)
    h(572,'Bot names lift',rush(1.52,-.72,.47,1),-16.21)
    # Left is a working list. The event print on the right has a different material.
    for j in range(6):
        click=layers(flick(13+j,.749+.079*j),instrument(j,.83+.02*j).to(-10.),nudge(360.+27.*j,.069,.004,.81).to(-7.34))
        h(582+[0,5,9,13,16,19][j],'Waitlist row %d rises'%(j+1),click,-18.-1.4*math.sin(1.39*j),-.72+.045*j)
    h(599,'The list settles',breath(.711,97,-.733,.166,.081,3190.), -16.84,-.32)
    h(608,'Artwork strips tighten',layers(rollers(2.04).to(-2.1),recording(1864,.663,.382,.43,1.73,420.,3550.).to(-7.6)),-16.24,.51)
    h(609,'An edge passes over the type',cinder(.423,1033,-1,125).band(1960.,9760.),-24.1,.38)
    h(619,'The artwork locks together',layers(press_field().speed(.76),instrument(1,.51).to(-6.2),nudge(freq(50),.15,.011,.64).to(-4.3)),-12.7,.34)
    h(638,'Data Bot finds a match',flick(3,1.18),-15.67,-.51)
    h(643,'The second address lights up',flick(3,1.421),-15.45,-.47)
    h(660,'Focus crosses to the two matching rows',layers(rush(.872,1.,.34,1),signalbend(50.,38.,.132,.27,.562,.68).to(-4.97)),-11.96,-.08)
    h(674,'The pair floats clear of the list',chamber(threads(69,.032,17).to(-3.),-11.66,.541,.112),-17.31)
    h(690,'Duplicate rows come together',layers(sail(1).mirror().speed(1.67).to(-3.1),nudge(124.,.15,.031,1.012).to(-5.4)), -14.4)
    h(699,'Single contact',layers(instrument(1,.745).to(-1.4),press_field(True).speed(.81),low(50).to(-2.25)),-11.3,-.05)
    h(703,'A highlight travels to the initials',layers(bead(74,.04),glint(81,-6.7,28),ring(62,.473,.31,.071,.003,.05).to(-6.)), -12.64,-.25)
    h(714,'Contact leaves the row',rush(1.439,1.,.47,1),-16.2,-.12)
    h(727,'The field fills with registrations',layers(rollers(1.415).band(362.,4360.).to(-1.1),cinder(.515,1312,.41,176).to(-4.6)), -19.6)
    h(731,'Drop to the surface of the list',layers(low(50),rush(.855,.65,.76,0,True).to(-4.8)), -12.1)
    h(744,'Focus travels across the badges',breath(.813,1721,-.619,.247,.123,4120.), -15.04)
    h(751,'The matches join',layers(cinder(.398,521,-1,48),silver(.538,.056).to(-7.3)), -20.1)
    h(759,'The duplicate count becomes clear',layers(flick(21,1.091),ring(74,.3,.49,.079,.003,.043).to(-7.51)), -13.6,-.24)
    h(782,'The last column lights up',silver(.572,.199), -23.2,.43)
    h(799,'Tilt to the dark side of the list',layers(breath(1.197,327,.51,.352,.127,3381.),rush(.773,1.,.81,1,True).to(-1.43)), -14.28)
    h(814,'The final count comes into focus',layers(low(38).to(-1.5),press_field().speed(.724),flick(3,.65).to(-4.)), -12.76)
    h(822,'Guests in the light',chamber(layers(threads(74,.024).to(-3.),silver(.479,.212).to(-5.4)),-13.,1.,.188), -18.55)
    h(835,'Rows roll across the horizon',layers(breath(1.282,640,-.86,.373,.21,4810.),cinder(.856,471,-.71,201).to(-4.6)), -18.21)
    h(851,'First edge catches the light',layers(silver(.74,.313).to(-2.5),glint(81,-1.3,9)), -21.15,-.34)
    h(877,'The count clears the upper edge',breath(.83,324,.61,.233,.146,4270.),-16.54)
def live(n=225):
    r=Recorder(n*T)
    initial(r)
    if n>225:native(r)
    if n>450:pathway(r)
    env=trim_env(n*T,108,round(.102*R))[:,None]
    music=read(bed)[:n*T]
    fx=r.mix.copy()
    # Isolate a little space around the moving bevel and team entrance.
    p=np.arange(len(music))/T
    duck=sum(-a*np.exp(-.5*((p-f)/w)**2) for f,a,w in [(0,2.1,13),(25,1.5,6),(62,.8,11),(110,2.1,11),(160,1.25,8),(202,1.,10),(228,.8,8),(269,1.1,14),(322,.77,9),(363,.9,28),(422,1.7,11),(449,2.4,8),(477,1.4,13),(499,1.5,19),(585,.7,12),(615,.8,10),(661,1.2,15),(698,1.,14),(742,1.17,15),(814,1.2,14)])
    master=music*gain(duck)[:,None]+fx
    master=np.where(abs(master)>.704,np.sign(master)*(.704+.164*np.tanh((abs(master)-.704)/.164)),master)
    for key,data in [('opening-layer',fx),('opening-mix',master)]:
        print(key,20*np.log10(abs(data).max()),20*np.log10((data**2).mean()**.5))
        sf.write(D/(key+'.wav'),data*env,R,'PCM_16')
if __name__=='__main__':live(int(sys.argv[1]) if len(sys.argv)>1 else 225)
