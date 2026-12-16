"""One human reply for the three returning customers. The official Linear signature closes the film."""
from product import *
import news,hinge
LINE=title('“It’s fixed.”',238.,X,480.)
SOURCE=LINE.select('“It’s')
ANSWER=LINE.select('fixed.”')
KEYS=tuple((LINE.select(txt),f) for txt,f in [('“I',2390.),('t',2395.),('’s',2401.),('fi',2410.),('x',2417.),('ed.”',2424.)])
SHEET=0xFFF2F3F9
INK=0xFF171827
VIVID=0xFF3F50B9
MUTED=0xFF556196
COLORS=(0xFF4E5FB8,0xFF388670,0xFFB55932)
SHADES=(0xFFDFE1FF,0xFFD8F3E9,0xFFFFE6D9)
SIGNATURE_WIDTH=624.
SAFE_FRAME=2586
def opening_sizes(f,born,i,v):
 # Each first contact encloses its own mark, even at the 45 degree angle.
 # These insets are measured in the plane of the cut from the outlines, with a little clear ink.
 u=(57.,60.,54.)[i]
 up=(67.,71.,54.)[i]
 down=(72.,71.,54.)[i]
 spread=ease(f,born+5.,born+22.)
 return mix(u,1372.,v),mix(up,1510.,spread),mix(down,1510.,spread)
def plate_at(f,i):
 born=2356.+i*2.
 v=ease(f,born,born+30.)
 if v<.001:return
 x,y,h,_=news.mark(f,i)
 center=along(x,y,X,news.REPLY_Y)
 width,before,after=opening_sizes(f,born,i,v)
 # Keep each joint midway between the live marks as they settle into the reply.
 places=[along(*news.mark(f,k)[:2],X,news.REPLY_Y) for k in range(3)]
 boundaries=(-1850.,.5*(places[0]+places[1]),.5*(places[1]+places[2]),1850.)
 lo,hi=boundaries[i:i+2]
 l=max(lo,center-width)
 r=min(hi,center+width)
 if l>=r:return
 ym=(x+y-X-news.REPLY_Y)/ROOT2
 return v,center,section(l-.48,r+.48,X,news.REPLY_Y,ym-before,ym+after)
def paper(d,f):
 p=ease(f,2356.,2396.)
 if p<.0005:return
 if p>.9995:d.field(SHEET);return
 # Three contact sheets registered to the marks. Each one opens onto the same clean face.
 for i in range(3):
  plane=plate_at(f,i)
  if plane is None:continue
  v,center,field=plane
  dye=(1.-smooth(f,2380.,2396.))*.83
  strength=sin(pi*v)
  color0=color(SHEET,SHADES[i],dye)
  with d.cut(field):
   d.field(color0)
   if strength>.01:
    g=grad(loc(center,-200.,X,news.REPLY_Y),loc(center,304.,X,news.REPLY_Y),
      (0.,alpha(WHITE,0.)),(.34,alpha(WHITE,.14)),(.53,alpha(WHITE,.96)),(.76,alpha(WHITE,.36)),(1.,alpha(WHITE,0.)))
    d.field(g,strength)
 if p>.998:d.field(SHEET,smooth(p,.998,1.))

def words(d,f):
 if f<2390.:return
 if f<2434.:
  for i,(piece,t) in enumerate(KEYS):
   enter=out(f,t,t+8.,2.4)
   if enter<.002:continue
   with d.pose(0.,14.*(1.-enter)):
    d.text(piece,INK if i<3 else VIVID,enter)
 else:
  contrasted(d,f,INK,VIVID)
  # Three small handoffs of light through one answer. The type stays registered throughout.
  for i,x in enumerate(news.REPLY_XS):
   t=2433.+i*13.8
   p=between(f,t,t+13.,t+17.,t+35.)
   if p<.001:continue
   v=norm(f,t,t+35.)
   dx=mix(-240.,190.,v)
   xx=x+dx
   light=grad((xx-197.,640.),(xx+196.,247.),(0.,alpha(COLORS[i],0.)),(.32,alpha(COLORS[i],.14)),
    (.49,alpha(COLORS[i],.81)),(.54,alpha(COLORS[i],.75)),(.76,alpha(COLORS[i],.14)),(1.,alpha(COLORS[i],0.)))
   d.text(LINE,light,.87*p)

def contrasted(d,f,left,right,amount=1.):
 pull=ease(f,2525.,2551.)
 if pull>.999:return
 with d.pose(0.,44.*pull,1.-.09*pull,pivot=(X,480.)):
  d.text(SOURCE,left,amount*(1.-pull))
  d.text(ANSWER,right,amount*(1.-pull))
def signatures(d,f):
 switched=None
 if 2356.<=f<2396.:
  switched=sk.Path()
  for j in range(3):
   plane=plate_at(f,j)
   if plane is not None:switched.addPath(plane[2])
 for i in range(3):
  x,y,h,angle=news.mark(f,i)
  pulse=crest(f,2432.+i*13.8,2451.+i*13.8,2476.+i*13.8)
  out0=ease(f,2505.+i*3.,2531.+i*3.)
  s=h*(1.+.069*pulse)*(1.-out0)
  # One silhouette. Exchange its ink precisely where the underlying stock changes.
  if switched is not None and not switched.isEmpty():
   with d.cut(switched,outside=True):avatar(d,i,x,y,s,c=hinge.MARKS[i],a=1.-out0,turn=angle)
   with d.cut(switched):avatar(d,i,x,y,s,c=COLORS[i],a=1.-out0,turn=angle)
  else:avatar(d,i,x,y,s,c=COLORS[i] if f>=2396. else hinge.MARKS[i],a=1.-out0,turn=angle)

def farewell(d,f):
 # A final material turn on the same axis as the opening. The artwork appears whole after it.
 if f<2515.:return
 if f>=2554.:d.field(BLACK);return
 u=ease(f,2515.,2554.)
 left=mix(-1.,-1310.,u)
 right=mix(1.,1310.,u)
 a=out(f,2515.,2521.,2.86)
 with d.cut(section(left,right)):
  d.field(BLACK,a)
  if .001<u<.992:
   p=sin(pi*u)
   for sign,x in ((1.,left),(-1.,right)):
    acetate(d,x,p,77.,560.,660.*sign*(2.*u-1.),PERI,sign)
   d.field(grad(loc(left,0.),loc(right,0.),(0.,alpha(INDIGO,.38)),(.45,alpha(BLACK,0.)),(.98,alpha(INDIGO,.18))),p)
  contrasted(d,f,WHITE,IRIS,a)
def imprint(d,f):
 if f<2551.:return
 p=out(f,2551.,2586.,2.31)
 a=out(f,2551.,2574.,2.19)
 if a>.002:signature(d,Y+28.*(1.-p),mix(599.,SIGNATURE_WIDTH,p),a)
def scene(d,f):
 if f<2342.:news.scene(d,f);return
 if f<2397.:
  hinge.depth(d,f)
  # Retire the whole thought together before a loose fragment can survive in the corner.
  legible=1.-ease(f,2362.,2373.)
  if legible>.002:
   with d.layer(legible,(184.,256.,1738.,757.)):
    news.sentence(d,f)
    news.good_news(d,f)
  paper(d,f)
 elif f<2554.:d.field(SHEET)
 if f<2554.:
  words(d,f)
  signatures(d,f)
  farewell(d,f)
 else:d.field(BLACK)
 imprint(d,f)
if __name__=='__main__':
 guard.budget(proj,10)
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 2451.)
 d.save('reply.png')
