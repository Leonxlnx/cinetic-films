"""Sunday Fetch, in one continuous moving illustration."""
from course import *
import garden
import invites as art
from breakpoints import title,title_unit
from typeplay import word,layout,baseline

TRANSFER={WIDE:2026,SQUARE:2040,AVATAR:2055,STORY:2048}

def windows(t,q,route):
 a=stage(t,q,route)
 if route==0:
  if q==AVATAR:
   r=lerp(a.rad,602.,quick(t,2156,2196))
   return centered(2*r,2*r,a.cx,a.cy,r)
  lag={STORY:17,SQUARE:5,WIDE:0}[q]
  v=quick(t,2164+lag,2204+lag)
  final={STORY:(-20,-20,696,H+20),WIDE:(638,-20,W+20,484),SQUARE:(638,427,1273,H+20)}[q]
  left,upper,right,lower=tween((a.x,a.y,a.right,a.bottom),final,v)
  return Rect(left,upper,right-left,lower-upper)
 if t<=TAKE:return a
 if q==AVATAR:return a
 lag={STORY:17,SQUARE:7,WIDE:0}[q]
 v=quick(t,2164+lag,2204+lag)
 ratio=quick(t,2167+lag,2195+lag)
 x=a.x;right=a.right
 if q==STORY:x=lerp(x,-10,v)
 else:x-=60*ratio
 if q==WIDE:right=lerp(right,W+10,v)
 else:right+=24*ratio
 y=lerp(a.y,-26,v)
 h=lerp(a.bottom,H+22,v)-y
 return Rect(x,y,right-x,h)
def bounds(t,route,open_only=False):
 p=P()
 for q in (STORY,SQUARE,WIDE,AVATAR):
  if open_only and t<(2164 if q==AVATAR and route==4 else TRANSFER[q]):
   continue
  a=windows(t,q,route)
  if q!=AVATAR:p.addRect(R(a.x,a.y,a.w,a.h))
  else:p.addCircle(a.cx,a.cy,a.w/2)
 p.setFillType(sk.PathFillType.kWinding)
 return p

def connected(c,t,route):
 p=hero.HERO.field
 f=1-smooth(t,2163,2226)
 y=gravity(t)
 garden.field_base(c,W,H,p,0,t)
 lift=on(t,2164,2211,2227,2271)if route==0 else 0
 garden.distance(c,W,H,y,p,t,1,cloud_offset=(-300+512*f if route==0 else -300),
       aperture=0 if route==0 else f,lift=lift,spread=166,early=1-smooth(t,2074,2148))
 garden.hillside(c,W,H,y,p,1,meadow=1)
 garden.borders(c,W,H,y,p,t,1,parallax=42*f if route==0 else 0)
 # A different cloud crossing is visible in the small circular crop.
 if route==1 and t<2179:
  k=1-quick(t,2160,2179)
  garden.birds(c,1517+13*hz(t,.17),297,.97*k,t,p)
 garden.foreground(c,W,H,y,p,t,1)

def page(c,t,q,slot):
 # The active pose is shared with the illustration about to run, so its
 # figure and words move independently. Other prints retain their contents
 # right up to each short change on an individual bass or guitar attack.
 if q==STORY:
  with cropped(c,*slot.parts()),move(c,slot.x,slot.y,slot.w/q.width):
   art.sky(c,q,t)
   art.poster_title(c,q)
   art.event_info(c,q)
   garden.foreground(c,q.width,q.height,q.height*q.y,q.field,t,q.family)
 else:linked.assembly(c,q,t,slot,linked.Cobalt,0)

def subject_type(c,t,num):
 if num==0:
  if t<TRANSFER[WIDE]:return
  if t>=2235:return hero.launch_type(c,t)
  a,b,d,_=title(WIDE,stage(TRANSFER[WIDE],WIDE,0))
  aa,bb,dd,_=title(hero.HERO,Rect(0,0,W,H))
  f=quick(t,TRANSFER[WIDE],2061)
  q=1-smooth(t,2160,2212)
  # The banner's two words stay on the banner even as its background
  # changes into the common horizon.
  for i,(before,after) in enumerate(((a,aa),(b,bb))):
   x,y,z=tween(before,(after[0]+204*q,after[1]+6*q,after[2]),f)
   title_unit(c,i,(x,y,z))
  if t<2194:
   x,y,z=tween(d,(1164,272,40),quick(t,2026,2069))
   with cropped(c,720,225,870,244):
    art.event_info(c,WIDE,x,y-127*leave(t,2161,2189),z)
  if t>=2194:
   x,y,z=dd
   with cropped(c,x-420,y-51,840,103):
    art.event_info(c,WIDE,x,y+88*(1-quick(t,2194,2228)),z)
  return
 if t>=2085:return hero.launch_type(c,t)
 now=linked.OUTPUT[STORY]
 a,b,d,_=title(STORY,now)
 aa,bb,dd,_=title(hero.HERO,Rect(0,0,W,H))
 # The two pieces of the invitation use different routes. "Sunday"
 # moves directly up to meet the returning word. "Fetch" dips behind
 # the edge of its own trim before reappearing above the new horizon.
 f=quick(t,2018,2061)
 x,y,z=tween(a,aa,f)
 arc_y=-24*arc(t,2018,2061)
 title_unit(c,0,(x,y+arc_y,z))
 if t<2047:
  v=leave(t,2013,2045)
  a2=title(STORY,stage(t,STORY,num))[1]
  x,y,z=a2
  with cropped(c,x-4*z,y-.89*z,8*z,1.26*z):
   title_unit(c,1,(x,y-1.6*v*z,z))
 if t>=2037:
  v=quick(t,2037,2071)
  x,y,z=bb
  with cropped(c,x-4*z,y-.89*z,8*z,1.26*z):
   title_unit(c,1,(x,y+1.6*(1-v)*z,z))
 x=lerp(d[0],dd[0],smooth(t,2026,2072))
 y=lerp(d[1],dd[1],snapin(t,2018,2056,.042,.8))
 z=lerp(d[2],dd[2],quick(t,2029,2063))
 art.event_info(c,STORY,x,y,z)
def print_chrome(c,t):
 if t<=2040:
  with move(c,0,-174*quick(t,2004,2036)):
   linked.spotlight(c,t)
  with move(c,0,196*quick(t,2015,2040)):
   linked.export_bar(c,t)
def penumbra(c,t,g,weight=.052):
 # Occlusion under each paw already falls off at liftoff. Keep the much
 # broader penumbra visible on the cream path during the large jump.
 # The sun sits to camera left. As the dog rises, the shadow under its
 # center of mass widens, softens and moves slightly to the right.
 d=max(0.,-min(g.pelvis.y,g.chest.y)-148)
 air=on(t,2055,2082,2267,2298)
 if d<.001 or air<.001:return
 rise=1-exp(-d/198)
 shade(c,g.center+6+.08*d,5,.52*g.length+104+d*.04,
       10+16*rise,hero.HERO.field.trunk,weight*air*rise)

def run_scene(c,t,num=0):
 if t<2223:
  rr(c,0,0,W,H,0,tint(linked.bp.BACKGROUND,CREAM,smooth(t,2014,2070)))
  # Never lay a second antialiased edge directly beneath an unopened
  # invitation. It creates a thin ring of green around the violet crop.
  if t>=TRANSFER[WIDE]:
   with mask(c,bounds(t,num,True)):connected(c,t,num)
 else:connected(c,t,num)
 for q in (WIDE,STORY,SQUARE,AVATAR):
  stop=TRANSFER[q]
  if q==AVATAR and num==4:stop=2164
  if t<stop:page(c,t,q,stage(t,q,num))
 subject_type(c,t,num)
 x,y,z,g,e=player(t,num)
 e=chase_eye(t,(x,y,z,g,e),num)
 def ground():
  with move(c,x,y,z):
   shadows(c,g,k=hero.HERO.field.trunk)
   penumbra(c,t,g)
  contact_shadow(c,t,num)
 if t<2223:
  with mask(c,bounds(t,num)):ground()
 else:ground()
 actor(c,x,y,z,g,e,kind(t),shadow=False)
 winning_ball(c,t,num)
 print_chrome(c,t)
if __name__=='__main__':
 arg=sys.argv[1]if len(sys.argv)>1 else 'options'
 if arg in ('options','plate','flight','approach'):
  s,c=dest(1539,869,PEN)
  times={'options':[(0,2130),(1,2130),(2,2130),(3,2130)],
         'plate':[(0,2020),(0,2037),(0,2052),(0,2066)],
         'flight':[(0,2094),(0,2161),(0,2218),(0,2280)],
         'approach':[(1,2087),(1,2148),(1,2197),(1,2250)]}[arg]
  for i,(r,t) in enumerate(times):
   with move(c,1+i%2*770,1+i//2*434,.3995),cropped(c,0,0,W,H):run_scene(c,t,r)
 else:
  s,c=dest(W,H,CREAM)
  run_scene(c,float(arg),int(sys.argv[2])if len(sys.argv)>2 else 0)
 write_snapshot(s,D/f'proof/stadium-{arg}.png')
