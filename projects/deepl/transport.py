"""Supplementary AAC transport check.

This asks only whether the complete stereo signal shifted in the encoder
or muxer. It cannot turn a weak isolated contact into a direct match.
Positive delays indicate a later arrival in the decoded program.
"""
from paper import *
import json
import soundfile as sf

RATE=48000
TICK=800
RADIUS=1560
HALF=15600
CONTACTS=(27,54,480,800,880,934,974,1094,1286,1547,1680,1747,1788,1854,2108,2249,2486,2559)

def compare(reference,observed,radius=RADIUS):
 # The FFT length covers the full linear convolution. Keep only offsets
 # at which both channels of the reference fit wholly in the observation.
 n=len(reference);k=len(observed)
 assert k==n+2*radius
 count=1<<(n+k-2).bit_length()
 a=np.fft.rfft(reference,count,axis=0)
 b=np.fft.rfft(observed,count,axis=0)
 dot=np.fft.irfft(np.sum(b*np.conjugate(a),axis=1),count)[:2*radius+1]
 pw=np.r_[0.,np.cumsum(np.sum(np.square(observed),axis=1))]
 den=(pw[n:]-pw[:-n])*np.sum(np.square(reference))
 score=np.clip(dot/np.sqrt(np.maximum(den,1e-20)),-1.,1.)
 idx=int(np.argmax(score))
 other=np.abs(np.arange(len(score))-idx)>192
 return dict(samples_late=idx-radius,ms_late=round(1000*(idx-radius)/RATE,6),
  coefficient=round(float(score[idx]),6),coefficient_at_zero=round(float(score[radius]),6),
  best_outside_4ms=round(float(score[other].max(initial=0)),6))

def transport(decoded,source,p,folder):
 watch=[]
 with sf.SoundFile(source) as track:
  assert track.channels==2 and track.samplerate==RATE
  for f in CONTACTS:
   local=(f-p.start)*TICK
   if local<HALF+RADIUS or len(decoded)-local<HALF+RADIUS:continue
   track.seek(f*TICK-HALF)
   x=track.read(2*HALF,dtype='float64',always_2d=True)
   y=decoded[local-HALF-RADIUS:local+HALF+RADIUS].astype(np.float64)
   result=compare(x,y)
   watch.append(dict(frame=f,**result))
 note={'scope':'Complete stereo waveform against the time-aligned pre-encode mix',
       'rate':RATE,'window_samples':HALF*2,'search_radius_samples':RADIUS,'records':watch}
 (folder/'transport.json').write_text(json.dumps(note,indent=2),encoding='utf-8')
 return dict(windows=len(watch),largest_absolute_shift_samples=max(abs(v['samples_late']) for v in watch),
             weakest_coefficient_at_zero=min(v['coefficient_at_zero'] for v in watch))

if __name__=='__main__':
 # Test both signs and an unchanged clock with a tiny synthetic pair.
 x=np.random.default_rng(16).normal(0,.1,(1080,2))
 for k in (-66,0,66):
  r=251
  y=np.zeros((len(x)+2*r,2))
  y[r+k:r+k+len(x)]=.9*x
  assert compare(x,y,r)['samples_late']==k
 print('The correlation clock distinguishes positive, negative and zero shifts.')
