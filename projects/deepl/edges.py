"""Recording analysis. Short private reels for sound design."""
from band import *
def shape(src):
 a=src.mean(axis=1)
 hp=bp(a,3150)
 lo=bp(a,52,650)
 def st(am):
  mx=peak(am)
  t=int(np.argmax(abs(am)))
  m=1+int(np.argmax(np.abs(am)>.112*mx))
  after=len(am)-int(np.argmax(np.abs(am[::-1])>.112*mx))
  return t,m,after
 k,m,e0=st(a)
 symbols=' ·:-=+*#@'
 points=[]
 for i in np.arange(k-.210*S,k+.310*S,secs(.010),dtype=int):
  if i<0 or i>=len(a):score=0
  else:score=(invdb(peak(a[i:i+secs(.01)])/peak(a))+46)/46.
  points.append(symbols[max(0,min(len(symbols)-1,round(score*8)))])
 print(f'{len(a)/S:.3f} {m/S:.4f} → {k/S:.4f} → {e0/S:.4f}',
       f'{invdb(peak(a)):4.1f} {invdb(rms(a)):5.1f}',
       '∥'+''.join(points)+'∥',f'{invdb(rms(lo)/rms(a)):4.1f} {invdb(rms(hp)/rms(a)):4.1f}')
def slices(real,k):
 if k=='heavy':
  return [(0.,1.02),(.99,3.10)]
 if k=='flick':
  points=np.array([.343,1.935,3.081,3.88,5.047,7.693,8.724,9.632,10.72,11.852,13.107,14.107,15.49,17.061,18.229,20.291,21.163,22.208,23.354,24.732])
  return [(max(0,f-.235),min(len(real)/S,f+.357)) for f in points]
 return [(0.,len(real)/S)]
def study():
 guard.budget(ROOT,10)
 reels=[[],[],[]]
 for k in ['heavy','flick']+[f'typewriter{j}' for j in range(1,9)]:
  src=read(ROOT/'sound'/(k+('.wav' if 'typewriter' in k else '.mp3')))
  print(k,len(src)/S,'correlation',round(float(np.corrcoef(src.T)[0,1]),2))
  for j,(a,b) in enumerate(slices(src,k)):
   clip=src[secs(a):secs(b)]
   print(f'{j+1:2d} {a:6.3f}',end=' ')
   shape(clip)
   rid=1 if k=='flick' and j>9 else 0
   if 'typewriter' in k:rid=2
   m=clip.mean(axis=1)
   reels[rid].extend([cut(m/peak(m),.006,.04),np.zeros(secs(.094))])
 for j,r in enumerate(reels):listen('sharp'+str(j),r)

def break_variations():
 guard.budget(ROOT,10)
 full=read(SCORE)
 music=sequence(full,[(14,48),(32,32)],trim=True)
 for j,rows in enumerate([[(1493.333,1573.333,2),(1493.333,1573.333,3),(1493.333,1573.333,4)],
                          [(1493.333,1546.667,3),(1520,1600,2),(1493.333,1600,3)]]):
  pieces=[]
  for start,restore,k in rows:
   out=stop(music,start,restore,k)
   y=out[at(1444):at(1656)].mean(axis=1)
   pieces.extend([cut(y,.018,.045),np.zeros(secs(.16))])
  listen('timing'+str(j),pieces)
if __name__=='__main__':
 study()
 break_variations()

