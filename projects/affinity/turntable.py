"""Bar edit of the credited recording. Only mixed cinema sound belongs in the movie."""
import bench as b
from functools import lru_cache
import numpy as np
from scipy import signal
import soundfile as sf
from fractions import Fraction
RATE=b.RATE
SAMPLES=b.AUDIO_FRAMES
SONG='between-moments'
SOURCE_BPM=90
BAR=142
BAR_SAMPLES=BAR*b.SPF
SOURCE_LENGTH=RATE*240//SOURCE_BPM
# source range, gain in dB. Ranges are half-open in album bars.
ARRANGEMENTS={
 'A':[(12,16,0),(4,8,-.25),(68,70,3),(2,4,3.8),(64,68,0),(70,74,3.6)],
 'B':[(20,24,0),(8,12,-.25),(16,18,-1),(3,4,3.8),(5,8,0),(12,14,0),(70,74,3.6)],
 'C':[(2,4,3.75),(12,16,0),(4,8,-.25),(68,70,3),(64,68,0),(70,74,3.6)]}
def level(value):
 return 10**(value/20)
def tape(source,scale):
 # Rational, common-clock resampling keeps stereo transients locked.
 rate=Fraction(scale).limit_denominator(12000)
 return signal.resample_poly(source,rate.numerator,rate.denominator,axis=0,window=('kaiser',8.2)).astype(np.float32)
def section(src,a,bars,n,lead=0,tail=0):
 start=round(a*SOURCE_LENGTH)
 pad=RATE//5
 piece=src[start-pad:start+bars*SOURCE_LENGTH+pad]
 drift=Fraction(BAR_SAMPLES,SOURCE_LENGTH)
 buf=tape(piece,drift)
 index=round(pad*float(drift))
 return buf[index-lead:index+n+tail]
def assemble(seq,source):
 y=np.zeros((SAMPLES,2),np.float32)
 target=0
 factor=BAR_SAMPLES/SOURCE_LENGTH
 stats=[]
 # Crossfades occur just BEFORE the common attack. Fade widths avoid old hits.
 for a,stop,db in seq:
  bars=stop-a
  p=target*BAR_SAMPLES; q=min(SAMPLES,p+bars*BAR_SAMPLES)
  pre=round(.052*RATE)if target else 0
  gap=round(.012*RATE)
  piece=section(source,a,bars,q-p,lead=pre)*level(db)
  if len(piece)<pre+q-p:raise ValueError((len(piece),pre+q-p))
  if pre:
   z=np.linspace(0,1,pre-gap,dtype=np.float32)[:,None]
   # A short equal-power splice except where deliberately returning to a held note.
   y[p-pre:p-gap]=y[p-pre:p-gap]*np.cos(z*np.pi/2)+piece[:pre-gap]*np.sin(z*np.pi/2)
  y[max(p-pre,p-gap):q]=piece[max(0,pre-gap):]
  stats.append(dict(bar=target,frame=target*BAR,bars=bars,origin=a,source_s=round(a*SOURCE_LENGTH/RATE,7),gain=db))
  target+=bars
 head=round(.0025*RATE)
 y[:head]*=np.sin(np.linspace(0,np.pi/2,head))[:,None]
 tail=round(.60*RATE)
 y[-tail:]*=np.cos(np.linspace(0,np.pi/2,tail))[:,None]**2
 return y,stats
def probe(y):
 import pyloudnorm as pyln
 meter=pyln.Meter(RATE)
 return float(meter.integrated_loudness(y)),float(np.max(np.abs(y)))
def render(version,source):
 y,meta=assemble(ARRANGEMENTS[version],source)
 loud,peak=probe(y)
 trim=min(-17.5-loud, -1.-20*np.log10(peak))
 print(version,'raw',round(loud,3),round(peak,5),'trim',round(trim,3),flush=True)
 x=y*level(trim)
 sf.write(b.P/'private'/f'cut{version}.wav',x,RATE,'PCM_24')
 return dict(version=version,track=SONG,bpm=round(14400/BAR,6),bar_frames=BAR,source_bpm=SOURCE_BPM,
             source_scale=SOURCE_LENGTH/BAR_SAMPLES,ranges=meta,trim=trim)
def session():
 data=b.decode('music/'+SONG+'.mp3')
 assert np.isfinite(data).all()
 print('Song',data.shape,'length',len(data)/RATE,flush=True)
 output=[]
 for v in ARRANGEMENTS:
  b.budget()
  output.append(render(v,data))
 b.write('tests/cuts.json',output)
if __name__=='__main__':session()
