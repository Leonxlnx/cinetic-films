"""Supplementary listening check for recurring notes in the edited score.

The standard timing evidence remains unchanged in matches.json. This
separate test uses a frequency-weighted cross-correlation with the *same*
isolated takes, so one loud pitched note does not dominate the clock.
All contacts have the same frequency and time windows.
"""
from paper import *
import json

S=48000
RADIUS=4080

def windowed(x):
 a=np.array(x,dtype='float64',copy=True)
 d=min(576,len(a)//8)
 if d:
  ramp=np.sin(np.linspace(0,np.pi/2,d))**2
  a[:d]*=ramp[:,None]
  a[-d:]*=ramp[::-1,None]
 return a

def volume(z):
 # A little spectral smoothing keeps a single nearly empty bin from
 # receiving the same importance as an entire short burst.
 power=np.sum(abs(z)**2,axis=1)
 band=np.convolve(power,np.ones(11)/11,'same')
 return np.sqrt(np.maximum(band,band.max()*1e-6+1e-16))

def locate(x,y,radius=RADIUS):
 # y is the section of the recording in which x might occur. Pad for
 # *linear* correlation and keep all complete fits of x into y.
 assert x.shape[1:]==(2,) and len(y)==len(x)+2*radius
 count=1<<(len(x)+len(y)-2).bit_length()
 a=np.fft.rfft(windowed(x),count,axis=0)
 b=np.fft.rfft(windowed(y),count,axis=0)
 raw=np.sum(np.conjugate(a)*b,axis=1)
 hz=np.fft.rfftfreq(count,1/S)
 low=np.clip((hz-115)/105,0,1)
 high=np.clip((13950-hz)/1800,0,1)
 z=raw/(volume(a)*volume(b))*low*high
 series=np.fft.irfft(z,count)[:2*radius+1]
 where=int(np.argmax(series));late=where-radius
 away=np.abs(np.arange(len(series))-where)>192
 second=float(series[away].max(initial=0.))
 med=np.median(series)
 mad=float(np.median(abs(series-med)))
 return dict(delay_samples=late,delay_ms=round(late/48,3),
   peak=round(float(series[where]),7),other_peak=round(second,7),
   robust_z=round(float((series[where]-med)/max(1.4826*mad,.0000001)),2))

def extract(program,frame,sample,x):
 start=frame*800-sample-RADIUS
 region=np.zeros((len(x)+2*RADIUS,2),np.float64)
 a=max(0,start)
 b=min(len(program),start+len(region))
 assert b>a
 region[a-start:b-start]=program[a:b]
 return region

def report(decoded,mix,folder,standard):
 locations=json.loads((mix/'registered.json').read_text('utf-8'))
 status={item['frame']:item for item in standard}
 points=[]
 with np.load(mix/'probes.npz') as collection:
  for row in locations:
   f=row['frame']
   x=collection['hit'+str(f)]
   y=extract(decoded,f,row['ref'],x)
   estimate=locate(x,y)
   target=status[f]
   points.append({'frame':f,'source':row['source'],**estimate,
       'difference_from_standard_ms':round(estimate['delay_ms']-target['delay_ms'],4),
       'standard_evidence':target['evidence']})
 data={'scope':'Alternate frequency weighting of the same isolated contacts',
       'rate':S,'radius_samples':RADIUS,'records':points}
 (folder/'phase.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
 return dict(count=len(points),largest_disagreement_ms=max(abs(k['difference_from_standard_ms']) for k in points),
             lowest_robust_z=min(k['robust_z'] for k in points),
             other_peak_separation=min(round(k['peak']-k['other_peak'],5) for k in points))

if __name__=='__main__':
 # Use a pitched, repeated left/right pair with quiet high-frequency
 # detail to test the delay sign. Test a positive, negative and zero lag.
 rng=np.random.default_rng(2026)
 a=np.arange(12800)/S
 f=np.array([220.,220.])
 x=np.cos((a*2*np.pi)[:,None]*f)+rng.normal(0,.082,(len(a),2))
 for k in (-66,0,66):
  r=721
  y=rng.normal(0,.012,(len(x)+2*r,2))
  y[r+k:r+k+len(x)]+=.2*x
  result=locate(x,y,r)
  assert result['delay_samples']==k,result
  print(k,result)

