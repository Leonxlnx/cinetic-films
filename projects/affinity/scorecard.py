"""Score, contact, reading and measured-motion clocks in a common strip.

The blue trace represents sound designed for contact. The orange trace is
the mixed recording. The sampled loudness plots are diagnostic frame RMS.
For delivery loudness and direct evidence use assurance.py and mastering.py.
"""
import bench as b
from PIL import Image,ImageFont,ImageDraw
import json,numpy as np,sys,os
from scipy import signal
from functools import lru_cache

N=b.N
C=b.SPF
PAGES=3
COLORS={'paper':'#151914','ink':'#e1ebdf','dim':'#9fad9e','read':'#acf07b',
        'music':'#ffb37d','sounds':'#75caff','move':'#f1f1db','weak':'#f9d56d'}
@lru_cache(28)
def rig(size):
 return ImageFont.truetype(str(b.path('assets/inter.ttf')),size)
def decibel(v):
 return 10*np.log10(1e-14+np.maximum(0,v))
def portion(file):
 x=b.decode(file)[:b.AUDIO_FRAMES]
 assert x.shape==(N*C,2)and np.isfinite(x).all()
 return x
def energy(x):
 # x may be mono or stereo.
 return (x*x).reshape(N,-1).mean(axis=-1)
def high(x):
 sos=signal.butter(2,[760,6500],fs=b.RATE,btype='band',output='sos')
 return signal.sosfilt(sos,x,axis=0).astype(np.float32)
def measure(x):
 m=x.mean(axis=-1)
 mono=energy(m)
 raw=energy(x)
 detail=energy(high(x))
 equal=energy(high(m))
 return dict(mono=mono,raw=raw,detail=detail,equal=equal)
def value(x,a,z):
 return float(decibel(x[max(a,0):min(N,z)].mean()))
def ratio(stereo,mono,a,z):
 return value(mono,a,z)-value(stereo,a,z)
def information(key,track,sounds,cues):
 out=[]
 frame_intensity=decibel(track['raw'])
 for cue in cues:
  f=cue['frame']
  lo,hi=f-4,f+6
  # Calls to overlapping field recordings are analyzed in aggregate. The
  # measured source evidence comes from direct edited references instead.
  mix=ratio(track['raw'],track['mono'],lo,hi)
  transfer=ratio(sounds['raw'],sounds['mono'],lo,hi)
  response=ratio(sounds['detail'],sounds['equal'],lo,hi)
  rec=dict(frame=f,stereo=round(value(track['raw'],lo,hi),2),
           mix_change=round(mix,2),spot_change=round(transfer,2),
           articulation_change=round(response,2))
  out.append(rec)
 spans=[(0,568),(568,1136),(1136,1420),(1420,1704),(1704,2272),(2272,2556),(2556,2592),(2592,2614),
        (2614,2636),(2636,2656),(2656,2676),(2676,2700)]
 release=[]
 for lo,hi in spans:
  release.append(dict(start=lo,end=hi,mix=round(value(track['raw'],lo,hi),2),
                      high=round(value(track['detail'],lo,hi),2)))
 b.write('tests/'+key+'-balance.json',dict(units='dB',cue_frame_window=[-4,6],edits=release,spots=out))
 for metric in ('mix_change','spot_change','articulation_change'):
  worst=sorted(out,key=lambda item:item[metric])[:3]
  print(metric,[(q['frame'],q[metric])for q in worst],flush=True)
 print('Close',[(q['start'],q['mix'])for q in release[-5:]],flush=True)
 return out

def chart(key='score'):
 assert os.getenv('CINETIC_JOB_CAPPED')
 if key=='score':
  source='private/mix-test.m4a'
  metrics='mix-test'
  actions=None
 else:
  import film
  d=film.DELIVERIES[key]
  assert d.count==2700
  source=d.output
  metrics=source.stem
  series=b.read(d.prefix+'-changes.json')
  actions=np.zeros(N,np.float64)
  for f,level,pmax,same in series:actions[f]=level
  actions=58.*np.clip(np.sqrt(actions/21.),0,1)
  print('Action',key,len(series),flush=True)
 out=measure(portion(source))
 b.budget()
 fx=measure(portion('private/effects.wav'))
 dubs=b.read('cues.json')
 evidence=b.read('tests/'+metrics+'-measured.json')
 assert [q['frame']for q in evidence]==[q['frame']for q in dubs]
 qualities={q['frame']:q['evidence']for q in evidence}
 b.budget()
 results=information(key,out,fx,dubs)
 width=1632
 page_h=288 if actions is not None else 224
 top=56
 prefix=120
 span=width-prefix-45
 frames=N//PAGES
 xunit=span/frames
 c=COLORS
 im=Image.new('RGB',(width,top+PAGES*page_h+24),c['paper'])
 g=ImageDraw.Draw(im)
 def label(x,y,msg,color='ink',size=14,anchor='lm'):
  g.text((x,y),msg,font=rig(size),fill=c.get(color,color),anchor=anchor)
 def loc(k):return prefix+round(float(k-start)*xunit)
 def trace(vals,y,color):
  xs=prefix+np.rint(np.arange(frames)*xunit)
  ys=np.rint(y-vals[start:start+frames])
  g.line([(int(x),int(q))for x,q in zip(xs,ys)],fill=c[color],width=2)
 label(20,25,'One file in Affinity',size=22)
 label(258,25,'Reading time, sound and action',size=17)
 label(610,25,'60 frames per second     •     800 samples per frame     •     142 frames per bar','dim',15)
 label(width-46,25,key.capitalize(),'read',16,'rm')
 levels=np.clip((decibel(out['raw'])+47)*1.51,0,66)
 details=np.clip((decibel(fx['raw'])+56)*1.33,0,62)
 for page in range(PAGES):
  start=frames*page
  stop=start+frames
  height=top+page*page_h
  tail=height+page_h-12
  for beat in np.arange(0,N,35.5):
   if start<=beat<stop:
    color='#424d43'if beat%142==0 else'#232c24'
    g.line((loc(beat),height+14,loc(beat),tail-12),fill=color,width=1)
  for sec in range(start//60,1+stop//60):
   label(loc(sec*60),height+4,str(sec)+' s','dim',11,'mm')
  for edge in [0,568,1136,1420,1704,2272]:
   if start<=edge<stop:g.line((loc(edge),height+12,loc(edge),tail-9),fill='#88745f')
  y=height+50
  label(20,y-12,'Reading','read',15)
  labels=[]
  for row in b.read('edit.json'):
   if 'line'not in row:continue
   a,z=row['readable'],row['read_until']
   if a>=stop or z<start:continue
   left=loc(max(a,start));right=loc(min(z,stop))
   g.line((left,y,right,y),fill=c['read'],width=4)
   # Label the larger part of a phrase spanning two strips and keep the
   # center close to the middle of its exact reading interval.
   if start<=(a+z)*.5<stop:labels.append(((left+right)*.5,row['line']))
  previous=prefix-8
  for j,(center,msg)in enumerate(labels):
   size=13
   side=rig(size).getlength(msg)
   origin=max(previous,center-side*.5)
   if j==len(labels)-1:origin=min(width-12-side,origin)
   if origin<previous:origin=previous
   if origin+side>width-12:
    while origin+side>width-12 and size>10:
     size-=1
     side=rig(size).getlength(msg)
   label(origin,y-14,msg,'read',size)
   previous=origin+side+13
  label(20,y+48,'Mix','music',15)
  trace(levels,height+120,'music')
  label(20,y+92,'Contact','sounds',15)
  trace(details,height+187,'sounds')
  for row in results:
   f=row['frame']
   if not start<=f<stop:continue
   col='sounds'if qualities[f]=='match'else'weak'
   x=loc(f)
   g.line((x,height+130,x,height+189),fill=c[col])
   label(x,height+199,str(f),col,11,'mm')
  if actions is not None:
   label(20,y+193,'Movement','move',15)
   trace(actions,height+270,'move')
  g.line((15,tail+3,width-15,tail+3),fill='#313b30')
 foot='Gold marks contacts without a reliable direct delay. Sound is frame RMS.'
 if actions is not None:foot+=' Movement is the square root of the mean absolute change in decoded luma.'
 label(20,im.height-15,foot,'dim',13)
 im.save(b.path('proof')/(key+'-strip.png'))
 return im
if __name__=='__main__':chart(*sys.argv[1:])
