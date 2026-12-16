"""Nibsail's invented illustration controls.

A single ink rail stays attached to the work surface. Left to right, the same mark, modes,
and working settings. The brush path itself becomes a motion guide on the canvas.
"""
from press import *
from nibsail import *
from cutter import RED
def B(i):return round(i*150/7)
RAIL=0x0a2436
QUIET=0x9cafb9
BONE=0xfff9ea
CORAL=0xff6945
ACTIVE=0x55ded0
PIGMENTS=(0xfe4726,0xffb042,0xfff3cf,0x2ec4b3,0x176c98)
MODE_X=(498,699,910)
CTX_X=(1242,1458,1665)
CTRL=0x025463
MOTION_INK=0x077a7b
def glyph(c,k,x,y,col=WHITE,size=39,a=1):
 if a<=0:return
 with saved(c,x,y,size/40):
  if k=='Ink':
   # Tapered pen, two facets and the breather hole.
   pen(c,'M-17 16L-13 0L-3 -5L5 3L0 13L-17 16ZM-17 16L-8 7',col,2.7,a)
   fill(c,'0 -8L14 -19Q17 -20 20 -15L8 0Z',col,a)
   dot(c,-7,6,2.7,col,a)
  elif k=='Motion':
   pen(c,'M-16 9C-10 -31 8 33 16 -9',col,2.65,a)
   dot(c,-16,11,3.8,col,a)
   dot(c,16,-11,4.2,col,a,2.5)
  elif k=='Loop':
   pen(c,'M11 -11C4 -18 -11 -17 -14 -5Q-16 4 -11 10L-11 3M-11 10L-18 10',col,2.6,a)
   pen(c,'M-9 13Q7 22 14 7Q18 -2 12 -9L19 -9M12 -9L12 -2',col,2.6,a)
   fill(c,'-3 -6L6 0L-3 6Z',col,a)
  elif k=='Wind':
   pen(c,'M-17 -5L0 -5C10 -5 5 -19 -2 -12M-12 1L12 1C19 1 19 -10 12 -8M-16 7L4 7C11 7 11 19 2 14',col,2.7,a)
  elif k=='Wave':
   pen(c,'M-17 8C-5 5 -5 -12 7 -12Q12 -12 16 -8Q5 -9 6 -1C7 8 14 7 18 5M-17 14Q-7 14 -1 9Q7 15 18 12',col,2.6,a)
  elif k=='Float':
   pen(c,'M-18 13Q-13 14 -9 10Q-4 14 0 11Q5 14 10 10Q16 14 18 12',col,2.6,a)
   with saved(c,-1,-5,1,-17):
    box(c,-10,-9,20,19,4,col,a,2.6)
    dot(c,0,0,2.4,col,a)
  elif k=='Pause':
   box(c,-10,-13,7,26,2,col,a)
   box(c,3,-13,7,26,2,col,a)
  elif k=='Play':
   fill(c,'M-10 -14Q-11 -18 -7 -16L17 -2Q19 0 16 2L-7 16Q-10 18 -10 14Z',col,a)
def badge(c,k,x,y,current,size=34,a=1,ctx=False):
 tw=width(k,size,480,-.017)
 x0=x-(tw+49)*.5
 t=blend(QUIET,BONE,current)
 g=blend(QUIET,(ACTIVE if ctx else CORAL),current)
 glyph(c,k,x0+17,y,g,36,a)
 copy(c,k,x0+49,y,size,t,480,-.017,a,align=0)
def nibsample(c,x,y,w=99,col=BONE,a=1):
 # Dry bristles end in a dozen unconnected lines.
 with saved(c,x,y,w/99):
  fill(c,'-53 9Q-19 8 -2 -4Q17 -17 50 -11Q28 -10 10 2Q-22 20 -53 9Z',col,a)
  pen(c,'M-51 8Q-21 7 2 -7T49 -11'.replace('T','Q20 -15 '),col,1.3,a*.9)
  pen(c,'M-43 13C-5 18 23 -11 46 -9',col,1,a*.64)
  for i in range(13):
   x0=-39+i*5
   pen(c,[(x0,7-i*.78),(x0+9,4-i*.78)],RAIL,.8,a*.54)
def palette(c,y,index=0,a=1):
 nibsample(c,1197,y,94,BONE,a)
 copy(c,'Gouache',1345,y,31,BONE,460,-.02,a)
 for j,col in enumerate(PIGMENTS):
  w=max(0,1-abs(index-j))
  x=1517+j*67
  dot(c,x,y,18+1.5*w,col,a)
  if w>0:dot(c,x,y,22+w*4,BONE,w*a,2.5)
def rail(c,mode=0,control=0,swatch=0,open=1,press=0,context=True,loop=0,brand_alpha=1):
 if open<=0:return
 # The body comes in from below the canvas. No other floating windows.
 with saved(c,0,127*(1-open)):
  top=954;cy=1014
  box(c,-2,top,1924,152,0,RAIL)
  brand(c,212,cy,42,CORAL,BONE,weight=500)
  pen(c,'M350 989L350 1039M1061 989L1061 1039',0x375261,1.55)
  for j,k in enumerate(['Ink','Motion','Loop']):
   active=max(0,1-abs(mode-j))
   badge(c,k,MODE_X[j],cy+press*2.7*active,active)
  anchor=MODE_X[min(int(mode),2)]
  u=mode-int(mode)
  bx=mix(anchor,MODE_X[min(2,int(mode)+1)],u)
  span=mix([102,168,132][min(int(mode),2)],[102,168,132][min(2,int(mode)+1)],u)+sin(pi*u)*48
  box(c,bx-span/2,top,span,5.5,2.5,CORAL)
  if not context:return
  with saved(c):
   c.clipRect(rect(1074,top+1,800,125))
   if mode<1:palette(c,cy+100*mode,swatch,1-ease(mode,0,.81))
   if 0<mode<2:
    my=cy+(mode-1)*100
    a=1-ease(abs(mode-1),0,.87)
    for j,k in enumerate(['Wind','Wave','Float']):
     level=max(0,1-abs(control-j))
     badge(c,k,CTX_X[j],my,level,32,a,True)
   if mode>1:
    a=1-ease(2-mode,0,.9)
    playback(c,cy+(mode-2)*100,loop,a)
@lru_cache(maxsize=1)
def recorded_motion():
 # Keep the three compact plots mechanically honest. These are the motion channels
 # the artist painted, sampled at the same origin as the four-second scene.
 from tide import START,ship,solve
 from wind import gust
 curves=np.array([(-gust(f),solve('shoal',1013,f),ship(f).rot) for f in range(START,START+241,2)])
 space=curves.max(axis=0)-curves.min(axis=0)
 assert np.max(np.abs(curves[-1]-curves[0]))<.001
 return ((curves-curves.min(axis=0))/space-.5).T*10.4
def playback(c,y,t=0,a=1):
 # Gust, surface height and pitch from the working scene. A single dot marks time.
 glyph(c,'Pause' if t>0 else 'Play',1164,y,ACTIVE,35,a)
 x0=1223;w=443
 for j,(channel,col) in enumerate(zip(recorded_motion(),[0xff7857,0x62c5b7,0xeeddb7])):
  vertices=[(x0+w*i/(len(channel)-1),float(y-16+j*16+h)) for i,h in enumerate(channel)]
  pen(c,vertices,col,3,a*.83)
 for x in [x0,x0+w]:
  for off in [-23,23]:dot(c,x,y+off,2.5,QUIET,a)
 x=x0+w*(t%1)
 pen(c,[(x,y-26),(x,y+25)],BONE,2.4,a)
 dot(c,x,y-28,5.5,ACTIVE,a)
 copy(c,'4.0 s',1762,y,30,BONE,460,-.02,a)
def stylus(c,x,y,r,col,a=1,contact=0,angle=0):
 """Nib cursor. A faithful little echo of the split breather in the signature."""
 if a<=0 or r<=0:return
 with saved(c,x,y,1-.095*contact,angle):
  dot(c,0,0,r+3.1,CARBON,a*.32,1.7)
  dot(c,0,0,r,col,a*.19)
  dot(c,0,0,r,SALT,a,.9+r*.062)
  dot(c,0,0,3.5+contact*1.6,col,a)
  pen(c,[(0,-r-4),(0,-r+4)],SALT,2.15,a)
def handle(c,x,y,fixed=False,col=MOTION_INK,s=1,a=1,pressed=0,angle=0):
 if s<=.01 or a<=0:return
 with saved(c,x,y,s*(1-.12*pressed),angle):
  if fixed:
   box(c,-11,-11,22,22,5,CARBON,.27*a,7)
   box(c,-11,-11,22,22,5,col,a)
   box(c,-11,-11,22,22,5,BONE,a,3)
   dot(c,0,0,3.5,BONE,a)
  else:
   dot(c,0,0,14,CARBON,.31*a,5)
   dot(c,0,0,13,col,a)
   dot(c,0,0,13,BONE,a,3.2)
   pen(c,[(0,-13),(0,-3)],BONE,2.4,a)
   dot(c,0,0,4,BONE,a)
def lead(c,p,t,moment=0,col=MOTION_INK,a=1,width=4,pinned=True,pressure=0,outline=SALT):
 """Guide and travelling dye. It exists only during a paint gesture or an edit."""
 if a<=0 or t<.0001:return
 p=aspath(p);m=sk.PathMeasure(p,False,4)
 seg=sk.Path()
 z=m.getLength()*sat(t)
 m.getSegment(0,z,seg,True)
 if outline:pen(c,seg,outline,width+3.8,a*.95)
 pen(c,seg,col,width,a)
 q=m.getPosTan(0)[0];r,h=m.getPosTan(z)
 for i in range(-1,int(z/42)+1):
  d=i*42+(moment*2.9)%42
  if 10<=d<=z-17:
   g=m.getPosTan(d)[0]
   dot(c,g.x(),g.y(),width*.6,BONE,a)
 if pinned:handle(c,q.x(),q.y(),True,col,a=a)
 angle=math.degrees(math.atan2(h.y(),h.x()))+90
 handle(c,r.x(),r.y(),False,col,a=a,pressed=pressure,angle=angle)

