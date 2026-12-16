"""Read the optically narrow spaces in the last English sentence."""
from decision import *
from geometer import Measure
import json

def positions(t):
 # Project the real outline through both lettered pages while they open.
 # The matrix here is the same one applied in decision.opening.
 x=lerp(X,AXIS,gentle(t,2296,2359))
 glyphs=[]
 for i,_,_ in TITLE.chars:
  side=-1 if i<TITLE.txt.index('which') else 1
  t0,t1=(2319,2355) if side<0 else (2330,2367)
  fraction=sin(pi*.5*roll(t,t0,t1))
  c=Measure()
  if not projected(c,x,side,fraction,depth=.68):continue
  c.translate(x-AXIS,0.)
  m=TITLE.part(i)
  a,b,_,_=outlines(m,.54)
  T0=np.asarray(c.m.get9(),np.float64).reshape(3,3)
  pts=T0@np.stack((a,b,np.ones_like(a)))
  coords=(pts[:2]/pts[2:3]).T.copy()
  seam_space=(coords[:,0]-x+TILT*(coords[:,1]-Y))*side/sqrt(1+TILT*TILT)
  glyphs.append((i,coords,float(seam_space.min())))
 return x,glyphs

def gaps(t):
 x,ink=positions(t)
 report={'frame':t,'seam_x':x,'nearest_seam':min((s,TITLE.txt[i]) for i,p,s in ink)}
 pairs={}
 for (i,p,s),(j,r,d) in zip(ink,ink[1:]):
  # Filter candidate pixel pairs using their ranges. Pairwise distances
  # are only needed near the closest ink, usually at a sloped stroke.
  px=p[:,0].max();rx=r[:,0].min()
  lo=px-43;hi=rx+43
  p0=p[p[:,0]>lo]
  r0=r[r[:,0]<hi]
  dx=p0[:,None,0]-r0[None,:,0];dy=p0[:,None,1]-r0[None,:,1]
  sep=math.sqrt(float(np.min(dx*dx+dy*dy)))
  pairs[TITLE.txt[i:j+1]+str(i)]=[round(sep,3),round(float(rx-px),3)]
 report['within_words']={k:a for k,a in pairs.items() if ' ' not in k}
 report['word_edges']={k:a for k,a in pairs.items() if ' ' in k}
 return report

if __name__=='__main__':
 item=gaps(2350)
 print(item)
 (ROOT/'work/spacing-2350.json').write_text(json.dumps(item,indent=2,ensure_ascii=False),encoding='utf-8')

