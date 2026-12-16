"""The result. Text physically lifts by the increase in measured contrast."""
from hold import *

@lru_cache(maxsize=8)
def cast():
 glyph=display(DATE,131,475,-.02)
 return glyph,[g for g in glyph.letters if g.text.strip()]
@lru_cache(maxsize=8)
def steps(mode=0):
 n=[52,32,72][mode]
 a,b=station(LIGHT),station(FIXED.ink)
 ramp=[from_meter(blend(a,b,i/n)) for i in range(n+1)]
 return ramp
def piece_times(f,index):
 # The pressure breaks first at the left shoulder, then travels underneath
 # the date. This is laid out in glyph positions rather than code points.
 turn=index*.89
 u=move(f,1142+turn,1163+turn,1.58)
 top=move(f,1152+turn,1170+turn,1.82)
 return (u,top,1-move(f,1178+turn,1207+turn,1.32))

def raised(c,f,mode=0,scale=1,axis=704):
 glyph,parts=cast()
 whole=1+.64*(1-move(f,1185,1232))
 w=glyph.w
 rack=steps(mode)
 total=len(rack)-1
 with local(c,960,axis,whole*scale):
  # A log-luminance arm measured relative to the original unpaired state.
  span=(FIXED.space-LOST.space)*258
  tops=[]
  for i,t in enumerate(parts):
   alpha,up,drain=piece_times(f,i)
   first=alpha*drain
   hi=span*first
   u=first*(i/11-.5)
   # Illuminate the front shoulder, as opposed to a pile of readable ghosts.
   wx=hi*(.28+u*.44);wy=hi*.73
   if mode==1:wx=hi*.35;wy=hi*.95
   if mode==2:wx=0;wy=hi*.97
   coat=from_meter(blend(station(LIGHT),station(FIXED.ink),up))
   rise=round(total*first)
   for j in range(rise):
    k=j/rise
    t0=j/rise
    col=rack[round(k*total)]
    if mode==0:col=change(LIGHT,FIXED.ink,s(k,.04,1)*.4)
    if mode==1:col=change(col,LIGHT,.09)
    if mode==2:col=glide(PINK,BLUSH,s(k,.23,.7))
    with local(c,-wx*(k-.5),-wy*(k-.5)):colorpath(c,t.path,col)
   tops.append((t.path,-wx*.5,-wy*.5,coat,first))
  for p,dx,dy,col,first in tops:
   with local(c,dx,dy):
    if mode==1 and first>.01:colorpath(c,p,LIGHT,1,3.8*first)
    colorpath(c,p,col)
def reliefs(c,f):
 mode=int(f//2000);f-=mode*2000
 canvas(c,PINK)
 raised(c,f,mode=mode,axis=540)

@lru_cache(maxsize=3)
def body(mode):
 n=84
 colors=[]
 ramp=steps(0)
 for j in range(n+1):
  a=j/n
  val=from_meter(blend(station(LIGHT),station(FIXED.ink),a))
  # A single polished plane catches light just before meeting the dark cap.
  f=exp(-((a-.81)/.17)**2)
  if mode==0:v=change(change(PINK,BLUSH,s(a,0,.7)),BLANC,.57*f)
  elif mode==1:v=change(change(val,PINK,.48),BLANC,.89*f+.15*(1-f))
  elif mode==2:v=change(change(val,PINK,.55),LIGHT,.33+.5*f)
  colors.append(v)
 return colors
def rising(c,f,mode=0,axis=713,zoom=None,develop=False):
 glyph,parts=cast()
 whole=1+.64*(1-move(f,1185,1232)) if zoom is None else zoom
 with local(c,960,axis,whole):
  depth=(FIXED.space-LOST.space)*235
  shade=body(mode)
  tops=[]
  for i,t in enumerate(parts):
   alpha,up,drain=piece_times(f,i)
   first=alpha*drain
   hi=depth*first
   rise=round((len(shade)-1)*first)
   for j in range(rise):
    u=j/rise
    with local(c,12*first*(.65-u),hi*(.67-u),1+first*.088*(u-.71),sy=1+first*.018*(u-.6)):
     colorpath(c,t.path,shade[round((len(shade)-1)*u)])
   coat=from_meter(blend(station(LIGHT),station(FIXED.ink),up))
   if develop and f<1149:
    # Let the entire date take the first impression from the right.
    # Only alter the ink strength. Every letter keeps its full silhouette.
    lag=(len(parts)-i-1)*.178
    coat=glide(PINK,coat,s(f,1138.+lag,1146.+lag))
   tops.append((t.path,-4.2*first,-.33*hi,1+.02552*first,1+.0072*first,coat,first))
  for p,dx,dy,z,zy,col,first in tops:
   with local(c,dx,dy,z,sy=zy):
    if mode>0 and first>.025:colorpath(c,p,LIGHT,1,1.3*first)
    colorpath(c,p,col)
def reliefs2(c,f):
 mode=int(f//2000);f-=mode*2000
 canvas(c,PINK)
 rising(c,f,mode=mode,axis=540)

