"""Aperture | field recordings, contact editing and the movement score.

A hard sync uses the recorded transient, never the beginning of a WAV file.
Soft movements and the reverse pressure rolls are separately identifiable.
No raw files, temporary stems or download URLs enter the movie.
"""
from pathlib import Path
from dataclasses import dataclass,asdict
from functools import lru_cache
from fractions import Fraction
from math import gcd
import sys,json,hashlib
import soundfile as sf
import numpy as np
from scipy.signal import resample_poly,sosfilt,butter
import score

SR=score.SR
FRAME=score.FRAME
ROOT=Path(__file__).resolve().parents[1]
FIELDS=ROOT/'music'/'contacts'
db=score.db
ease=score.ease

@lru_cache(maxsize=12)
def original(identity):
    path=FIELDS/(identity+'.wav')
    meta=json.loads(path.with_suffix('.json').read_text(encoding='utf-8-sig'))
    if hashlib.sha256(path.read_bytes()).hexdigest()!=meta['sha256']:
        raise ValueError(f'Contact {identity} source changed')
    x,sr=sf.read(path,dtype='float32',always_2d=True)
    div=gcd(sr,SR)
    return resample_poly(x.mean(1),SR//div,sr//div).astype('f4')

def fade(x,start=.0016,end=.013):
    a=min(len(x)//3,int(SR*start));b=min(len(x)//2,int(SR*end))
    if a:x[:a]*=ease(np.arange(a)/a)
    if b:x[-b:]*=ease(np.arange(b)[::-1]/b)
    return x
def stereo(mono,level,pan):
    theta=(1.+pan)*np.pi*.25
    g=np.array([np.cos(theta),np.sin(theta)])*np.sqrt(2.)*db(level)
    return mono[:,None]*g[None,:]
@dataclass(frozen=True)
class Event:
    frame:int
    action:str
    reel:str
    hit_ms:float
    lead_ms:float
    tail_ms:float
    level:float
    rate:float=1.
    pan:float=0.
    hp:float=125.
    lp:float=14000.
    offset_ms:float=0.
    space:float=.05
    def sound(self):
        return take(self)
@dataclass(frozen=True)
class Move:
    first:int
    end:int
    reel:str
    a_ms:float
    b_ms:float
    level:float
    reverse:bool=False
    pan:float=0.
    hp:float=240.
    lp:float=5900.

@lru_cache(maxsize=192)
def take(event):
    """Edit a specific microphone contact, preserving its original anchor."""
    k=event
    data=original(k.reel)
    hit=round(k.hit_ms*SR/1000)
    a=max(0,hit-round(k.lead_ms*SR/1000))
    b=min(len(data),hit+round(k.tail_ms*SR/1000))
    if not a<=hit<b:raise ValueError(event)
    factor=Fraction(1/k.rate).limit_denominator(120)
    x=resample_poly(data[a:b],factor.numerator,factor.denominator)
    ix=round((hit-a)*float(factor))
    x=sosfilt(butter(2,[k.hp,k.lp],btype='bandpass',fs=SR,output='sos'),x)
    fade(x)
    x/=max(.0001,np.max(np.abs(x)))
    source=stereo(x,k.level,k.pan)
    if k.space:
        source=np.pad(source,((0,2500),(0,0)))
        for ms,fraction in [(11.,1.),(19.,.53),(31.,.34),(47.,.23)]:
            j=round(ms*SR/1000)
            source[j:j+len(x)]+=stereo(x,k.level,-k.pan)*k.space*fraction
    return source.astype('f4'),ix/SR

def movement(k:Move):
    """Tight filtered pre-lap from the camera's own air and motor noise."""
    data=original(k.reel)
    a=round(k.a_ms*SR/1000);b=round(k.b_ms*SR/1000)
    x=data[a:b]
    if k.reverse:x=x[::-1]
    n=(k.end-k.first)*FRAME
    if n<20:raise ValueError(k)
    factor=Fraction(n,len(x)).limit_denominator(420)
    x=resample_poly(x,factor.numerator,factor.denominator)
    x=x[:n] if len(x)>=n else np.pad(x,(0,n-len(x)))
    x=sosfilt(butter(3,[k.hp,k.lp],btype='bandpass',fs=SR,output='sos'),x)
    x/=max(.0001,np.max(np.abs(x)))
    t=np.linspace(0,1,n)
    env=(ease(t/(.77 if k.reverse else .18))*
         ease((1.-t)/(.135 if k.reverse else .72)))
    spread=(t-.5)*.24
    theta=(k.pan+1.+spread)*np.pi*.25
    return ((x*env*db(k.level)*np.sqrt(2.))[:,None]*
            np.stack((np.cos(theta),np.sin(theta)),axis=-1)).astype('f4')

@dataclass(frozen=True)
class Servo:
    first:int
    end:int
    track:str
    a_frame:float
    b_frame:float
    reel:str
    a_ms:float
    b_ms:float
    level:float
    pan_l:float
    pan_r:float
    hp:float=350.
    lp:float=6300.
    pitch:float=.37
    profile:str='linear'

@lru_cache(maxsize=1)
def motor_keys():
    path=ROOT/'source'/'native-motion.json'
    return {k:d['samples'] for k,d in json.loads(path.read_text(encoding='utf-8-sig')).items()}

def servo(k):
    """Speed and sound pressure follow the actual object's velocity.

    The native recording runs through a monotonic variable-speed read-head.
    A gentle base speed preserves its tiny bearing harmonics in the tails.
    """
    data=original(k.reel)
    a=round(k.a_ms*SR/1000);b=round(k.b_ms*SR/1000)
    if a<0 or b>len(data) or a>=b:raise ValueError((k,len(data)/SR))
    n=(k.end-k.first)*FRAME
    if n<20:raise ValueError(k)
    steps=k.end-k.first
    table=motor_keys()[k.track]
    u=np.linspace(0,1,steps*12+1)
    if k.profile=='smooth':u=ease(u)
    coord=np.interp((k.a_frame+(k.b_frame-k.a_frame)*u-1.)*8.,np.arange(len(table)),table)
    speed=np.abs(np.gradient(coord))
    s=np.max(speed)
    if s<1.e-7:raise ValueError(('Static actuator',k))
    t=np.arange(n)/float(n)
    v=np.interp(t,np.linspace(0,1,len(speed)),speed/s)
    v=uniform(v,round(SR*.014))
    phase=np.cumsum(1.-k.pitch+k.pitch*v)
    phase=(phase-phase[0])/(phase[-1]-phase[0])
    x=data[a:b].astype('f8')
    peak_rate=np.diff(phase).max()*len(x)
    anti_alias=min(SR*.46,SR*.44/max(1.,peak_rate))
    x=sosfilt(butter(4,anti_alias,fs=SR,output='sos'),x)
    y=np.interp(phase*(len(x)-1.),np.arange(len(x)),x)
    y=sosfilt(butter(3,[k.hp,k.lp],btype='bandpass',fs=SR,output='sos'),y)
    env=(v**.67)*ease(t/.071)*ease((1.-t)/.072)
    y=y*env
    y/=max(.0001,np.max(np.abs(y)))
    pan=(1.+k.pan_l+(k.pan_r-k.pan_l)*phase)*np.pi*.25
    g=np.stack((np.cos(pan),np.sin(pan)),axis=-1)*np.sqrt(2.)*db(k.level)
    return (y[:,None]*g).astype('f4')

def uniform(x,n):
    from scipy.ndimage import uniform_filter1d
    return uniform_filter1d(x,n,mode='nearest')

class Design:
    def __init__(self):
        self.events=[]
        self.moves=[]
        self.servos=[]
        self.ducks=[]
    def add(self,*args,**kwargs):self.events.append(Event(*args,**kwargs))
    def move(self,*args,**kwargs):self.moves.append(Move(*args,**kwargs))
    def servo(self,*args,**kwargs):self.servos.append(Servo(*args,**kwargs))
    def dip(self,f,depth=.68,lead=.039,tail=.15):self.ducks.append((f,depth,lead,tail))
    def tap(self,f,title,db_=-12.,variant=0,pan=0.,speed=1.,**kw):
        taps=[('0029',192.42,68.),('0029',298.08,58.),
              ('0029',385.38,91.),('0029',515.29,78.),
              ('0029',1544.1,83.),('0029',1661.58,92.),
              ('1742',100.,105.),('1742',245.17,78.)]
        code,where,length=taps[variant]
        self.add(f,title,code,where,6.8,length,db_,speed,pan,**kw)
    def detent(self,f,title,db_=-16.,variant=0,pan=0.,speed=1.,**kw):
        hits=(77.,312.15,858.,1049.29,1910.02,2311.,2913.,3413.06)
        self.add(f,title,'0036',hits[variant],8.,97.,db_,speed,pan,**kw)
    def bus(self,first,end,music_db=-4.15,sfx_db=0.):
        """One true 48 kHz edit. The proof uses the same timeline."""
        lo,hi=first*FRAME,end*FRAME
        music=score.cut('A')[lo:hi].copy()*db(music_db)
        design=np.zeros_like(music)
        def put(at,src):
            a=max(lo,at)
            b=min(hi,at+len(src))
            if a<b:design[a-lo:b-lo]+=src[a-at:b-at]
        for c in self.events:
            source,hit=c.sound()
            put(c.frame*FRAME+round(c.offset_ms*.001*SR)-round(hit*SR),source)
        for k in self.moves:put(k.first*FRAME,movement(k))
        for k in self.servos:put(k.first*FRAME,servo(k))
        dips=np.zeros(len(music),'f4')
        for f,level,lead,tail in self.ducks:
            j=f*FRAME-lo
            a=max(0,j-round(lead*SR));b=min(len(music),j+round(tail*SR))
            if b<=a:continue
            u=(np.arange(a,b)-j)/SR
            amp=ease(1.+u/lead)*ease(1.-u/tail)*level
            dips[a:b]=np.maximum(dips[a:b],amp)
        music*=db(-dips)[:,None]
        design*=db(sfx_db)
        program=music+design
        # The excerpt's boundaries must never add a transient of their own.
        if first>0:program[:320]*=ease(np.arange(320)/320)[:,None]
        if end<2700:program[-2400:]*=ease(np.arange(2400)[::-1]/2400)[:,None]
        return program.astype('f4'),music.astype('f4'),design.astype('f4')

def surface(s):
    # Nine quiet leaves, with the longer final one distinguished by the
    # spring of the original switch recording. Follow the actual 3D rotor.
    for i,f in enumerate((493,496,499,502,505,508,511,514,518)):
        if i==8:s.detent(f,'Seat the last iris leaf',-14.2,0,.12,1.31,lp=8300.)
        else:
            db_=[-16.,-18.65,-22.3,-19.,-23.,-21.,-22.,-18.][i]
            s.tap(f,f'Fit iris leaf {i+1}',db_,[0,4,0,2,4,2,4,1][i],
                  .24*np.cos(i*2*np.pi/9),1.48-i*.039,hp=390.,lp=9100.)
    s.detent(539,'Seat the mode dial',-11.9,3,-.03,.82,hp=150.,lp=10400.)
    s.move(548,558,'2923',17,119,-26.,False,-.17,580.,4300.)
    s.tap(555,'Add the sync rail',-16.5,6,-.21,.85)
    s.tap(564,'Place microphone holes',-19.,2,.13,1.43)
    s.move(568,576,'0011',1395,1506,-25.,True,.01,470.,4600.)
    s.tap(616,'Open the Shading pie',-13.4,6,0.,.99,lp=12900.)
    s.move(632,658,'2941',21,114,-23.1,True,.02,180.,3900.)
    s.tap(657,'Apply Material Preview',-10.4,7,.055,.92,lp=11800.)
    s.dip(657,.83,.038,.157)
    s.tap(698,'Select the grip',-13.7,0,-.17,1.05)
    s.move(727,739,'0011',1403,1481,-28.3,True,-.13,270.,4000.)
    s.tap(780,'Open Base Color',-12.5,5,-.10,.99)
    s.tap(806,'Take the HSV selector',-16.2,4,-.085,.93,lp=10900.)
    s.tap(882,'Release the orange swatch',-15.,3,-.09,.98)
    s.tap(923,'Grab Roughness',-14.,6,-.25,1.06)
    s.tap(963,'Set Roughness to 0.430',-15.,1,-.28,.97)
    s.move(977,989,'2923',10,106,-26.4,True,.13,355.,6100.)
    s.dip(780,.47)



def workshop(s):
    # The first entrance belongs to the picked figure in the score.
    s.move(28,45,'0011',3608,3718,-25.1,True,-.18,190.,4100.)
    s.tap(43,'Select the startup cube',-12.4,6,-.085,.94)
    s.tap(49,'Enter Edit Mode',-17.5,2,.02,1.26,hp=335.,lp=9200.)
    s.move(59,73,'2923',17,119,-31.,False,.13,480.,4050.)
    s.tap(87,'Accept the housing scale',-14.9,3,.12,.87)
    s.tap(102,'Grab Bevel Amount',-13.9,4,.22,1.)
    s.tap(129,'Grab Bevel Segments',-15.,1,.19,1.02)
    s.move(130,155,'2941',325,534,-28.3,True,.06,370.,3740.)
    s.tap(156,'Finish the radius',-16.,7,.21,.9,lp=8300.)
    s.detent(171,'Seat the grip on the seal',-14.1,2,-.25,.84,hp=190.,lp=7400.)
    s.tap(187,'Select the original rib',-16.5,0,-.084,1.09)
    s.tap(215,'Grab the Array count',-13.5,6,.22,1.01)
    # A quiet, accelerating zipper. The transient spacing is taken from the
    # actual count changes. Let the mechanical last click ring out by itself.
    times=(218,223,227,230,233,236,239,242,246,251,256)
    for i,f in enumerate(times):
        n=i+2
        if n==12:s.detent(f,'Land rib 12',-14.9,0,-.033,1.28,hp=320.,lp=8100.)
        else:
            db_=[-19.,-23.,-22.,-18.7,-20.4,-23.25,-18.95,-23.,-19.8,-19.2][i]
            s.tap(f,f'Land rib {n}',db_,[0,2,4,0,2,4,2,0,4,2][i],
                  -.36+.03*i,1.08+i*.043,hp=630.,lp=9150.)
    s.move(264,289,'2941',5,199,-27.9,False,-.16,320.,4700.)
    s.tap(297,'Open Add',-12.75,7,-.12,.96)
    s.tap(349,'Choose Cylinder',-12.0,5,.05,.97)
    s.dip(349,.64)
    s.move(372,394,'0011',1278,1381,-25.9,True,.105,270.,5700.)
    s.tap(406,'Confirm the inset',-15.,4,.13,1.02)
    s.tap(428,'End the extrusion',-15.,3,.08,.91)
    s.move(441,456,'2923',7,119,-23.9,True,.10,330.,5020.)
    s.detent(455,'Catch the knurled ring',-15.35,6,.045,.93,hp=175.,lp=8100.)
    s.move(462,483,'0011',3604,3711,-23.,True,.012,125.,7400.)
    s.detent(488,'Tighten the baffle',-16.,3,.02,1.23,hp=265.)

def illuminate(s):
    # The jack has one distinct touch from each of the two mouse recordings.
    s.tap(1036,'Take the Normal output',-13.,0,-.13,1.)
    s.tap(1065,'Feed Normal to the shader',-11.,7,.13,.98)
    s.move(1099,1109,'2923',9,103,-28.,True,.08,305.,4100.)
    s.tap(1153,'Pick the Area light',-14.8,2,-.20,1.02)
    s.tap(1180,'Confirm its position',-17.,3,.09,.96)
    s.tap(1209,'Select Rendered shading',-12.4,6,.27,.87)
    s.tap(1250,'Adjust Area power',-14.5,4,.22,1.06)
    s.move(1257,1291,'0011',1403,1530,-25.,True,.19,275.,3460.)
    s.tap(1293,'Set 790 watts',-14.6,5,.21,.99)
    s.dip(1293,.53)

def animate(s):
    # The break physically turns the mode dial. Three rotating pieces have
    # different masses and speeds, heard from the same listening position.
    s.detent(1312,'Start the selector',-10.95,5,.08,.96,hp=130.,lp=11700.)
    s.servo(1312,1331,'dial',6.,22.,'2923',3.,126.,-24.,.05,-.08,310.,5700.)
    s.detent(1332,'Seat the aperture setting',-14.9,1,-.07,1.07,hp=250.,lp=9300.)
    s.servo(1352,1393,'focus',1.,47.,'2941',196.,622.,-25.7,.06,-.18,380.,4800.)
    s.tap(1394,'Scrub front-cell travel',-12.7,6,-.15,1.)
    s.servo(1395,1433,'cell',1.,37.,'2941',7.,617.,-23.9,.10,-.18,
            344.,4900.,pitch=.26,profile='smooth')
    s.tap(1433,'Stop the scrub on frame 37',-16.,1,.068,1.03)
    s.move(1444,1461,'0011',3667.,3762.,-30.,True,.06,372.,4000.)
    s.tap(1496,'Take the Timeline playhead',-14.5,0,.08,1.07)
    s.tap(1531,'Take the Y rotation field',-12.8,2,.21,1.)
    s.servo(1531,1562,'iris',47.,56.,'2923',5.,124.,-25.45,-.08,-.14,270.,4300.,.32)
    s.tap(1562,'Set the closed position',-16.,3,.18,1.04)
    s.tap(1577,'Key the closed diaphragm',-10.7,7,.21,.93)
    s.dip(1577,.88,.036,.16)
    s.tap(1620,'Scrub inside the Graph Editor',-14.55,0,.05,.94)
    s.tap(1663,'Select the last rotation key',-13.4,4,.18,.99)
    s.tap(1693,'Place the key on frame 72',-14.4,5,.13,.92)
    s.tap(1701,'Follow the edited curve',-17.,2,.095,1.09)
    s.tap(1731,'Jump to First Frame',-13.55,3,-.05,.95)
    s.tap(1762,'Play animation',-11.35,6,.01,.95)
    s.dip(1762,.67)
    # Playback stays farther from the microphone than the final shot.
    s.servo(1762,1798,'cell',1.,37.,'2941',7.,599.,-26.,.11,-.16,370.,4380.)
    s.detent(1817,'Preview the iris shut',-16.85,2,.03,.98,hp=235.,lp=8450.)
    s.tap(1858,'Stop playback',-13.75,7,.01,1.1)
    s.tap(1905,'Open the Render menu',-12.65,0,-.17,.99)
    s.move(1944,1966,'0011',1393.,1535.,-22.15,True,-.08,140.,4100.)
    s.tap(1963,'Start Render Animation',-11.2,5,-.105,.98)
    s.dip(1963,.9,.047,.093)

def photography(s):
    # The 20° and 180° motor recordings follow the velocity
    # of the camera's keyed actions.
    s.servo(2052,2080,'dial',7.,22.,'2923',0.,134.,-24.8,.17,-.25,275.,5900.,.43)
    s.detent(2080,'Latch the aperture setting',-11.8,3,-.25,.88,hp=132.,lp=10100.)
    s.servo(2089,2185,'cell',1.,37.,'2941',4.,648.,-20.8,.17,-.17,243.,4570.,.35)
    s.servo(2126,2212,'focus',14.84,47.,'2941',111.,579.,-24.0,.07,-.24,340.,5100.,.31)
    s.detent(2151,'Stop the outer sleeve',-17.7,6,-.05,1.19,hp=230.,lp=9200.)
    s.detent(2185,'Stop the front cell',-15.85,4,-.08,1.01,hp=115.,lp=7270.)
    s.move(2274,2295,'0011',3479.,3570.,-23.,True,.025,197.,3400.)
    # Eight beats for the portrait, without editorial effects.
    s.move(2524,2542,'0011',1418.,1537.,-24.6,True,.008,260.,3400.)
    s.detent(2588,'Half-press the release',-15.,2,-.04,.92,hp=192.,lp=8100.)
    s.servo(2598,2613,'iris',47.,56.,'2923',4.,132.,-23.8,-.064,.018,199.,6000.)
    # Keep both attacks of the same camera shutter recording. The speed is
    # set by their measured distance, so closure and flash align together.
    rate=(1395.02-1257.77)*.001*60./8.
    s.add(2621,'Release the shutter','0011',1395.02,167.,410.,-8.1,rate,
          0.,hp=92.,lp=14900.,space=.095)
    s.dip(2613,1.47,.05,.155)
    s.dip(2621,1.98,.058,.205)

def design():
    s=Design()
    workshop(s);surface(s);illuminate(s);animate(s);photography(s)
    s.events.sort(key=lambda c:c.frame)
    return s

