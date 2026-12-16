"""One rotation. Digital stereo mix. All source recordings are fetched separately."""
import numpy as np,soundfile as sf
from scipy import signal,ndimage
from functools import lru_cache
import pyloudnorm as pyln
import json
from pathlib import Path
ROOT=Path(__file__).parent
FILES=ROOT/'sound'
SR=48000; N=SR*40; B=6/13
def db(n):return np.power(10.,np.array(n)*.05)
def dbfs(x):return float(20*np.log10(1e-10+x))
def at(s):return int(round(s*SR))
def filt(x,cut=0,mode='lowpass',order=2):
 if cut==0:return x
 return signal.sosfilt(signal.butter(order,cut,mode,output='sos',fs=SR),x,axis=0)
@lru_cache(None)
def source(i):
 p=FILES/(str(i)+('.mp3' if i==1079 else '.wav'))
 if not p.exists():p=ROOT.parent/'work'/p.name
 a,s=sf.read(p,always_2d=True)
 if a.shape[1]==1:a=np.tile(a,(1,2))
 return signal.resample_poly(a,SR,s,axis=0)
def paste(dest,x,start_s):
 k=at(start_s);a=max(k,0);b=min(len(dest),k+len(x))
 if a<b:dest[a:b]+=x[a-k:b-k]
def envelope(t,keys):
 tx,ys=zip(*keys)
 return np.interp(t,tx,ys)
def fade(x,start=.004,end=.025):
 n=min(at(start),len(x));m=min(at(end),len(x))
 if n:x[:n]*=np.sin(np.linspace(0,np.pi/2,n))[:,None]**2
 if m:x[-m:]*=np.cos(np.linspace(0,np.pi/2,m))[:,None]**2
 return x
def music():
 base=source(1079)
 out=np.zeros((N,2))
 # preserve the opening, rejoin on phrase boundaries, and land on the recording's own ending
 for begin,cut,count in [(0,0,32),(32,48,40),(72,184,15)]:
    src=at(cut*B+.036)
    lead=.032 if begin else .0
    x=base[src-at(lead):src+at(count*B)].copy()
    paste(out,fade(x,lead or .003,.032),begin*B-lead)
 # Fill the last breath with the space of the original chord.
 tailStart=at(79.86*B)
 tail=out[tailStart:].copy()
 for j in range(1,8):
    paste(out,tail[:,::(-1 if j%2 else 1)]*.22*.66**(j-1),tailStart/SR+j*.193)
 t=np.arange(N)/SR/B
 # Hollow out the centre of the music while the UI reads. Open it for the dial and flight.
 keys=[(0,.35),(3,1.25),(6.7,.1),(8,-1.7),(12,-1.2),(15.1,.15),(16,.12),(20.5,-1.3),(25,-1.6),(28,0),(31,0),(32,-.4),(36,-.1),(39,-1.5),(41,-2.4),(48,-1.6),(52,-1.4),(55,0),(60,-1.35),(63.8,1.3),(67,.4),(72,.6),(77,-.7),(79.5,.1),(80,1.15),(85,0)]
 gain=envelope(t,keys)
 for cue,lead,atten,release in [(7.68,.37,4,.37),(11.98,.2,2,.22),(15.95,.68,13,.065),(26.2,.26,4,.26),(34.15,.66,16,.21),(41.32,.37,3,.32),(44.45,.29,3,.16),(48,.27,2,.17),(58.29,.21,3,.16),(63.78,.65,19,.24),(72,.38,2,.11),(79.98,.45,4,.14)]:
    gain-=atten*np.exp(-((t-cue)/np.where(t<cue,lead,release))**2*1.6)
 p=envelope(t,[(0,.79),(2,.27),(5,.03),(7.7,.25),(9,.46),(14,.31),(15.9,.95),(16.08,0),(19,0),(25,.1),(27,.28),(29,0),(38,0),(40,.3),(41.14,.55),(42.7,.24),(53,.04),(55,.0),(61,.22),(63.92,.94),(64.21,.0),(74,.12),(77.5,.19),(79.89,.5),(80,.0)])
 out=out*(1-p[:,None])+filt(out,1700)*p[:,None]
 out*=db(gain)[:,None]
 return fade(out,.006,.42)
FX=np.zeros((N,2))
cues=[]
def fx(i,beat,level,role,hit=.0,a=0,b=None,speed=1.,pan=0,low=0,reverse=False,tail=.026):
 x=source(i);b=b or len(x)/SR
 raw=x[at(a):at(b)]
 if reverse:raw=raw[::-1]
 if speed!=1.:raw=signal.resample_poly(raw,100,round(speed*100),axis=0)
 y=filt(filt(raw.copy(),37,'highpass'),low)
 y=fade(y,.0016 if hit-a<.02 else .006,tail)
 y*=np.array([np.sqrt(1-pan),np.sqrt(1+pan)])
 # references are relative to the loudest 40 ms of the recording
 env=ndimage.uniform_filter1d(np.mean(y*y,axis=1),min(len(y),at(.04)))
 y*=db(level-dbfs(np.sqrt(max(env))))
 align=(hit-a if not reverse else b-hit)/speed
 paste(FX,y,beat*B-align)
 cues.append(dict(id=i,action=role,frame=round(beat*B*60),seconds=round(beat*B,4),trim=[a,round(b,3)],transient=hit,speed=speed,pan=pan,level=level))
def foley():
 fx(1486,.58,-26,'air over the limb',1.04,0,3.8,.89,-.1,1300,tail=.86)
 fx(1530,1.72,-31,'prompt mask',.355,.23,.49,.79,-.08,6100)
 fx(2384,3.64,-32,'second mask',.103,.015,.29,.88,.13,6200)
 fx(1482,7.23,-25,'collapse into composer',.96,.22,1.6,1.07,.2,2300,True,.28)
 fx(2070,8.48,-26,'send circle catches',.006,0,.24,.8,.25)
 # Individual strokes alternate with the close-mic typing section.
 fx(1387,8.54,-25,'typing',4.885,4.812,6.53,1.16,-.075,7800,tail=.09)
 for t,i,pan in [(8.79,0,-.17),(9.23,1,-.04),(9.88,2,.07),(10.54,1,.1),(11.27,0,.13),(11.69,2,.14)]:
    onset=[.011,.221,.442][i]
    fx(2534,t,-26 if t<11 else -23,'key',onset,max(onset-.009,0),onset+.128,.91+.09*i,pan,7600)
 fx(2997,12.05,-22,'open picker',.001,0,.226,.854,.26,9000)
 fx(1530,12.43,-27,'menu settles',.356,.22,.53,1,.16,9000)
 fx(2585,15.92,-20,'switch down',.001,0,.141,.87,.15,8200)
 fx(2857,16.35,-19,'switch catches',.096,.0,.235,.77,.13,6300)
 fx(563,16.37,-23,'resonance',.16,0,1.66,1.25,0,370,tail=.34)
 fx(1471,17.35,-25,'macro lens',.43,0,1.16,.83,-.24,3000,tail=.21)
 fx(1461,19.93,-26,'rotate to title',.16,0,.45,.86,-.38)
 fx(3124,20.49,-25,'toggle seats',.014,0,.095,.7,-.31,6400)
 fx(2384,23.53,-26,'name retracts',.106,0,.326,.77,-.28,6000,True)
 fx(1117,26.24,-20,'send',.132,.081,.235,.75,.22,8500)
 fx(2070,26.71,-24,'handoff',.005,0,.225,.7,.12,3200)
 fx(1049,28.28,-26,'clock opening',.081,0,.308,.72,.01,7600)
 for j,t in enumerate([28.93,29.52,30.01,30.46,30.84,31.17,31.44,31.66,31.84]):
    q=[.11,.40,.70,1.00][j%4]
    fx(1063,t,-28+j*.64,'escapement',q,q-.021,q+.122,.84+j*.052,.22*np.sin(j),5300,tail=.033)
 fx(1482,34.38,-23,'dial opens',.96,.65,1.88,1.24,.14,1800,tail=.42)
 fx(166,37.46,-26,'surface resolves',.33,.14,.735,1.1,.19,2800)
 fx(3124,39.82,-27,'preview',.013,0,.08,.9,-.21)
 fx(1130,41.25,-21,'test catches',.209,.14,.34,.63,-.23,4700)
 fx(1530,44.33,-24,'pull open diff',.356,.19,.52,.76,-.07,5000)
 fx(2534,44.94,-26,'old line',.01,.0,.43,1.2,-.16,5900)
 fx(2534,46.56,-24,'new line',.22,.19,.62,1.27,.09,7100)
 fx(1830,47.73,-25,'apply',.109,.079,.26,.68,.13,4300)
 fx(2384,50.06,-25,'back to test',.105,0,.33,.62,.25,4800)
 fx(3124,51.01,-23,'first pass',.013,0,.138,.8,-.25,7400)
 fx(3124,51.93,-22,'second pass',.013,0,.138,1.03,-.21,8000)
 fx(1461,55.25,-25,'enter Atlas',.16,0,.47,.8,.18,3500)
 fx(2997,58.26,-22,'grab',.001,0,.12,.92,-.16,9000)
 fx(1049,60.1,-31,'slider ratchet',.05,.0,.241,.5,0,4100)
 fx(2579,61.76,-23,'release',.063,.0,.18,.88,.18,6600)
 fx(1486,64.14,-21,'orbital dive',1.04,.46,4.26,.94,.06,3100,tail=.72)
 fx(563,64.04,-26,'orbital landing',.16,.0,1.6,.89,.06,290,tail=.58)
 fx(1482,71.88,-27,'dawn',.96,0,2.1,.74,-.08,1400,True,.38)
def render():
 mu=music()
 foley()
 meter=pyln.Meter(SR)
 loud=meter.integrated_loudness
 print('music',loud(mu),'fx',loud(FX))
 y=filt(mu+FX,27,'highpass')
 # stereo-linked lookahead with a smooth gain curve and an oversampled peak check
 for _ in range(2):
    y*=db(-14.35-loud(y))
    pk=ndimage.maximum_filter1d(abs(y).max(axis=1),at(.036))
    reduction=np.maximum(0,20*np.log10(1e-8+pk)+1.85)
    g=ndimage.uniform_filter1d(ndimage.uniform_filter1d(reduction,at(.018)),at(.012))
    print('peak reduction',max(g),'mean',np.mean(g))
    y*=db(-g)[:,None]
 truepeak=dbfs(abs(signal.resample_poly(y,4,1,axis=0)).max())
 if truepeak>-1.55:y*=db(-1.55-truepeak)
 print('integrated',round(loud(y),3),'peak',round(min(truepeak,-1.55),3))
 out=ROOT.parent/'work';out.mkdir(exist_ok=True)
 sf.write(out/'master.wav',y,SR,subtype='PCM_24')
 (ROOT/'cues.json').write_text(json.dumps(cues,indent=2),encoding='utf-8')
if __name__=='__main__':render()

