"""The sound of a side. Three, four and five are also the frequency
multipliers of a single wooden xylophone attack, tuned to the recording.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
PROJECT=HERE if HERE.name!='sealed' else HERE.parents[2]
sys.path.insert(0,str(PROJECT.parent))
import guard
guard.gentle()
import json,subprocess as sp
from functools import lru_cache
import soundfile as sf
from scipy import signal,ndimage
from fractions import Fraction
import numpy as np
from clockwork import *
D=PROJECT/'private'
S=PROJECT/'scratch'
RATE=48000
IN=116.026
TURN=38.4
CUT=64.
ROOT=82.40689
# Centre of the sustained partial, measured after the wooden attack.
HIT=1428.375
# At the lowest pitch, the two lobes in the original xylophone attack
# would occupy over 50 ms. Drop almost ten cycles between them. The
# partial in the attack is a touch flat of the sustained note. Waveform
# correlation places the strongest match at 334.6 to 335.1 source samples.
WOOD_BRIDGE={'skip':335,'lead':25,'blend':42}
# The stage gain precedes the short look-ahead. Programme trim follows it
# so the recording-to-effect balance stays identical to the screening.
STAGE_GAIN=4.35
TRIM=.32
def at(t):return round(t*RATE)
def clears(row):
    # Invert the easing in crossing.timing. The chalk click follows the
    # exact instant the moving hypotenuse reaches the middle of this row.
    p=(row+.5)/5.
    return 3.672+(SLIDE-3.672)/(1.+((1.-p)/p)**(1./1.802))
def db(k):return np.power(10.,np.asarray(k)/20.)
def rms(y):return float(np.sqrt(np.mean(y*y)+1.e-10))
def fade(n,a=.02,b=.04):
    t=np.arange(n,dtype='f')/RATE
    return (np.sin(np.clip(t/max(.00001,a),0.,1.)*np.pi*.5)**2*np.sin(np.clip(t[::-1]/max(.00001,b),0.,1.)*np.pi*.5)**2)[:,None]
def decode(path,begin=None,duration=None):
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','1']
    if begin is not None:cmd+=['-ss',str(begin)]
    if duration is not None:cmd+=['-t',str(duration)]
    cmd+=['-i',str(path),'-vn','-sn','-filter_threads','1','-ar',str(RATE),'-ac','2','-threads','1','-f','f32le','pipe:1']
    return np.frombuffer(sp.check_output(cmd),np.float32).reshape(-1,2)
@lru_cache(28)
def sound(name):
    if name.startswith('ui/'):return decode(PROJECT.parent/'assets/kenney-interface'/(name[3:]+'.ogg'))
    if name=='glide':return decode(D/'glide-full.mp3',0.,7.1)
    return decode(D/(name+'.mp3'))
def join_bar(x,p,speed,bridge):
    drop,lead,blend=(round(bridge[k]/speed) for k in ('skip','lead','blend'))
    stop=lead+blend
    if not (0<drop<p and 0<lead<stop<len(x)-drop):
        raise ValueError('The strike does not cover its phase edit.')
    y=x[drop:].copy()
    y[:lead]=x[:lead]
    v=np.sin(np.linspace(0,np.pi/2,blend))[:,None]**2
    y[lead:stop]=x[lead:stop]*(1.-v)+y[lead:stop]*v
    # Match the strike's original integrated energy at this pitch.
    y*=np.sqrt(np.sum(x*x)/np.sum(y*y))
    return y,p-drop
def sample(recording,trim,attack,speed,rms_db,pan,passband,taper,reverse,bridge=None):
    i,j=map(at,trim)
    original=sound(recording)[i:j]
    excerpt=original[::-1].copy() if reverse else original.copy()
    p=at(attack)-i if not reverse else j-at(attack)-1
    if not (0<=p<len(excerpt)):raise ValueError((recording,trim,attack))
    if speed!=1.:
        ratio=Fraction(1./speed).limit_denominator(480)
        excerpt=signal.resample_poly(excerpt,ratio.numerator,ratio.denominator,axis=0)
        p=round(float(ratio)*p)
    filt=signal.butter(2,passband,'bandpass',fs=RATE,output='sos')
    x=signal.sosfilt(filt,excerpt,axis=0).astype('f')
    x*=db(rms_db)/rms(x)
    x*=np.sqrt(np.array([[1.-pan,1.+pan]],'f'))
    x*=fade(len(x),*taper)
    if bridge:return join_bar(x,p,speed,bridge)
    return x,p
class Desk:
    def __init__(self,length=DURATION,start=0.):
        self.length=length;self.start=start;self.n=at(length)
        self.times=np.arange(self.n,dtype='d')/RATE+start
        self.effects=np.zeros((self.n,2),'f')
        self.rows=[]
    def place(self,t,action,key,before,after,attack,rms_db=-28,speed=1.,pan=0.,passband=(48.,17500.),taper=(.018,.085),reverse=False,bridge=None):
        if t<self.start-2. or t>self.start+self.length+2.:return
        guard.budget(PROJECT)
        row=dict(recording=key,trim=[before,after],attack=attack,speed=speed,rms_db=rms_db,pan=pan,passband=passband,taper=taper,reverse=reverse)
        if bridge:row['bridge']=dict(bridge)
        x,p=sample(**row)
        delay=at(t-self.start)
        i=delay-p
        a=max(0,i);b=min(self.n,i+len(x))
        if a>=b:return
        self.effects[a:b]+=x[a-i:b-i]
        meta=dict(frame=round((t-self.start)*FPS),action=action,attack_sample=delay,start_sample=i,**row)
        self.rows.append(meta)
    def note(self,t,k,name,spl=-29.,pan=0.,o=1):
        self.place(t,name,'bar',0.,.142,.0077,spl,k*o*ROOT/HIT,pan,
                   passband=(72.,9000.),taper=(.003,.17),bridge=WOOD_BRIDGE)
    def central(self):
        def hit(t,*args,**kwargs):self.place(t+ASSEMBLY,*args,**kwargs)
        def note(t,*args,**kwargs):self.note(t+ASSEMBLY,*args,**kwargs)
        note(.121,3,'Nine cells',-30.,-.32,2)
        note(.521,4,'Sixteen cells',-30.,.21,2)
        hit(1.233,'Equation retracts','tilt',2.705,3.389,3.046,-32.,1.61,-.37,taper=(.09,.12))
        # The words stop moving visibly before the mathematical end of
        # the ease. The second chalk accent meets the period at 25.708 s.
        hit(1.502,'Same','chalk',1.331,1.702,1.544,-30.7,1.12,-.36,taper=(.051,.077))
        hit(1.704,'Pieces','chalk',1.768,2.067,1.931,-29.3,1.07,-.32)
        hit(2.773,'Three strides away','glide',.384,1.483,1.041,-34.2,1.52,-.17,passband=(76.,3400.),taper=(.142,.177))
        hit(3.056,'Four strides out','tilt',2.588,3.38,3.062,-31.6,.89,.33,taper=(.16,.19))
        for t,k,side in [(SHORT,3,-.25),(LONG,4,.34)]:
            hit(t,'Corner locks '+str(k),'block',.112,.417,.1614,-28.3,[0,0,0,.864,1.15][k],side,taper=(.014,.15))
            note(t+.003,k,'Length '+str(k),-29.,side)
        hit(4.21,'Parallel slide','glide',.532,1.62,1.02,-32.6,.913,.13,taper=(.34,.234),passband=(48.,7300.),reverse=True)
        for k in range(5):hit(clears(k),'Passing row '+str(k+1),'chalk',.014,.126,.031,-35.,1.28+.138*k,-.067*k,taper=(.004,.025))
        hit(SLIDE,'Diagonal fits','block',.118,.515,.161,-25.,.624,.0,taper=(.018,.151))
        note(SLIDE+.005,5,'Long side rings',-27.,-.11)
        note(SLIDE+.013,5,'Octave reflection',-33.,.16,2)
        hit(5.945,'Straighten','tilt',2.764,3.56,3.067,-35.1,.811,-.024,taper=(.18,.365),reverse=True)
        hit(6.414,'Rows reset','block',.133,.352,.162,-28.9,1.245,.19,taper=(.012,.094))
        for j in range(5):
            hit(6.88+.139*j,'Column '+str(j+1),'chalk',.012,.133,.031,-39.1,1.22+.109*j,.19*(j-2),taper=(.004,.036))
            hit(7.55+.139*j,'Row '+str(j+1),'chalk',1.494,1.658,1.545,-39.1,1.56-.072*j,.31,taper=(.012,.036))
        hit(MID_TURN+.013,'Two turns','tilt',2.716,3.396,3.074,-37.9,1.62,-.21,taper=(.11,.144))
        note(PRODUCT+.004,5,'Factor',-28.74,-.09)
        hit(PRODUCT+.019,'Multiplication sign','block',.127,.281,.161,-35.,1.82,.12,taper=(.006,.03))
        hit(9.252,'Split the product','glide',1.411,2.218,1.932,-36.,1.45,.09,passband=(71.,2920.),taper=(.12,.168))
        note(9.613,5,'Upper edge',-30.5,-.05,2)
        note(9.642,5,'Right edge',-29.,.29)
        hit(10.21,'Read along the ruled edge','chalk',.429,1.818,1.142,-32.,1.47,-.15,taper=(.32,.19),reverse=True)
        hit(INK_CENTER,'Change of ink','block',.117,.488,.163,-27.5,.75,.0,taper=(.007,.17))
        note(INK_CENTER+.005,5,'The diagonal',-29.42,.0)
        hit(11.203,'Return to four','tilt',2.723,3.381,3.039,-33.,1.37,.13,taper=(.17,.142))
        hit(11.534,'I see it','chalk',2.126,2.443,2.274,-29.4,.965,-.3,taper=(.066,.07))
    def music(self,track):
        if track=='life':
            y=decode(D/'life.mp3',78.94,self.length+.05)[:self.n]
            return y*(db(-22.)/rms(y))
        y=decode(D/'cipher.mp3',IN+self.start,self.length+.05)[:self.n].copy()
        if self.start+self.length>TURN-.17:
            t=self.times
            first=max(0,at(TURN-self.start-.24))
            final=decode(D/'cipher.mp3',IN+self.start+first/RATE+CUT,(self.n-first)/RATE+.05)[:self.n-first]
            fadein=np.sin(np.clip((t[first:]-TURN+.16)/.23,0.,1.)*np.pi*.5)**2
            y[first:]=y[first:]*(1.-fadein[:,None])+final*fadein[:,None]
        level=np.interp(self.times,[0.,11.1,12.41,12.75,16.,24.,26.5,29.3,32.,38.,38.5,41.,44.8],
                    [6.8,7.3,6.,-3.1,-3.3,-4.5,-5.7,-4.6,-4.1,-4.7,-4.3,-3.,0.])
        return y*db(level)[:,None]
    def mix(self,track='cipher'):
        y=self.music(track)+self.effects
        y=y*fade(self.n,.052,.197)
        y*=db(STAGE_GAIN)
        crest=ndimage.maximum_filter1d(np.max(np.abs(y),axis=1),size=at(.017),mode='nearest')
        gain=np.minimum(1.,.724/(crest+1.e-7))
        y*=ndimage.uniform_filter1d(gain,size=at(.009))[:,None]
        return (y*db(TRIM)).astype('f')
    def export(self,pcm,cues,track='cipher'):
        sf.write(pcm,self.mix(track),RATE,subtype='PCM_24')
        cues.write_text(json.dumps(self.rows,indent=2),encoding='utf-8')
