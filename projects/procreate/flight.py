"""Windward / takeoff, the last stroke and the measured signature."""
from tern import *
from nibsail import *
from wind import sail_mesh
from editor import handle
from bisect import bisect_right
VIEWS=(Pose.pinned(744,398,(907,526),2.85,.45),
       Pose.pinned(812,350,(874,419),2.60,-1.7),
       Pose.pinned(822,358,(815,391),2.45,-.8))
DETAIL=VIEWS[2]
FIRST_WIDE=2229
LOCK=2609
BIRD_HATCH=2166
def keycurve(f,rows):
 # Physical keys have explicit derivatives in pixels per output frame.
 i=max(0,min(len(rows)-2,bisect_right([r[0] for r in rows],f)-1))
 a,x,dx=rows[i];b,y,dy=rows[i+1]
 t=phase(f,a,b)
 return mix(x,y,smooth(t))+t*(1-t)*(b-a)*mix(dx,-dy,t)
def gauze_anchor(f):
 # Exactly recover the center of the painted emblem from the running sail net.
 q=sail_mesh('main',f)
 x0,y0=q[0,0,2:4];x1,y1=q[-1,-1,2:4]
 sx=(-216.0-x0)/(x1-x0)*(q.shape[1]-1)
 sy=(-330.0-y0)/(y1-y0)*(q.shape[0]-1)
 i=int(sx);j=int(sy)
 pt=mix(mix(q[j,i,:2],q[j,i+1,:2],sx-i),mix(q[j+1,i,:2],q[j+1,i+1,:2],sx-i),sy-j)
 return ship(f)(*pt)
def span_angle(f):
 # The upstroke folds at the wrist. The return is slightly faster and the tips lag the body.
 clock=(f-2197)/41
 q=2*pi*clock
 flap=move(f,2170,2203,1.42)
 release=ease(f,2428,2363)
 summit=phase(f,2385,2448)
 open_wing=.24+.036*sin(q*.51)
 first=math.cos(q+.12*sin(q)-.1)
 motion=.142+.92*first
 wing=mix(open_wing,motion,flap*release)
 wing=mix(wing,.76+sin(phase(f,2401,2478)*pi)*.09,smooth(summit))
 chase=sin(q)*flap*release*.77
 arch=mix(1.33,.81+.18*cos(q-.81),flap)
 arch=mix(arch,.29,smooth(summit))
 return wing,chase,arch
def in_flight(f):
 x=keycurve(f,[(2173,748,.45),(2204,807,3.98),(2229,936,6.1),(2296,1296,3.24),(2327,1356,.1),(2379,1158,-6.64),(2422,835,-9.6),(2456,344,-22.3),(2491,-1237,-71),(2507,-2701,-101)])
 y=keycurve(f,[(2173,379,-.55),(2195,347,-2.61),(2229,293,-1.47),(2292,231,-.3),(2326,246,1.12),(2390,397,3.54),(2423,514,2.24),(2452,537,-.89),(2490,346,-7.2),(2507,175,-9.44)])
 sz=keycurve(f,[(2178,.991,0),(2214,1.12,.004),(2272,1.39,.006),(2332,1.91,.013),(2394,3.45,.042),(2428,5.51,.086),(2456,7.86,.058),(2485,8.86,.016),(2507,9.12,.006)])
 flap=(f-2197)/41*tau
 pressure=ease(f,2168,2200)*ease(f,2425,2385)
 y-=pressure*sz*10.51*cos(flap+pi*.43)
 # Keep the near primary inside the sky as the bank turns the bird towards us.
 y+=18*ease(f,2285,2315)*ease(f,2372,2345)+46*ease(f,2326,2355)*ease(f,2393,2362)
 pitch=keycurve(f,[(2172,15,-.13),(2201,17,0),(2256,11,-.18),(2307,3.6,-.18),(2373,-6.7,-.14),(2420,-9,0),(2460,8.7,.26),(2496,14,.01)])
 pitch+=1.69*pressure*cos(flap+.41)
 yaw=keycurve(f,[(2166,63,-.21),(2220,31,-.18),(2256,28,.06),(2303,52,.96),(2330,88,1.31),(2361,122,.78),(2414,144,.29),(2458,154,.25),(2504,158,-.01)])
 bank=keycurve(f,[(2163,-4.7,.05),(2203,-7,-.26),(2238,-17.3,-.03),(2281,-6,.43),(2317,15,.74),(2351,36.8,.14),(2383,25.9,-.31),(2425,11,-.13),(2454,22,.58),(2492,43,.27)])
 bank+=2.9*pressure*sin(flap+.28)
 grip=ease(f,2195,2176)
 wing,chase,arch=span_angle(f)
 tail=-.04+.13*chase+.057*sin(waterclock(f))
 bias=.05*sin(flap*.6)
 if grip>.001:
  # Registration pose from a weighted fit to seven painted landmarks. The full
  # volume starts curled into the pressed pigment. A small crouch precedes release.
  px,py=gauze_anchor(f)
  x=mix(x,px+4.12,grip);y=mix(y,py+2.16,grip)+4.73*rising(f,2176,13)
  yaw=mix(yaw,67.67,grip)
  pitch=mix(pitch,2.38,grip)
  bank=mix(bank,-8.98,grip)
  arch=mix(arch,1.67,grip)
  wing=mix(wing,.591,grip)-.104*rising(f,2178,15)
  chase=mix(chase,.49,grip)
  tail=mix(tail,-.59,grip)
  bias=mix(bias,-.41,grip)
 sz=mix(sz,1.146,ease(f,2215,2177))
 flat=ease(f,2200,2171)
 return Tern(x,y,sz,yaw,pitch,bank,wing,chase,arch,tail,bias,flat)
@lru_cache(maxsize=5)
def visible_net(key):
 # Material-space landmarks include both edges of each primary, the cap, bill
 # and tail. Transparent corners of the net have no say in shutter length.
 if key in ('tern_tail','tern_wing'):u,v=flightspan(key)
 else:_,u,v=trunk(key)
 coat=source(key)
 x=np.clip(np.int32((u-coat.x)*coat.den),0,coat.w-1)
 y=np.clip(np.int32((v-coat.y)*coat.den),0,coat.h-1)
 return np.where(coat.data[y,x,3]>76)
def witnesses(body,p):
 return np.concatenate([net[visible_net(k)][:,:2] for k,net in body.scene(p)])
def exposure(f,view,shutter,k):
 # Fractional exposure over the entire bird, informed by the fastest visible barb.
 # Two endpoints remain in the same shot at each cut.
 radius=shutter*.5
 a=witnesses(in_flight(f-radius),view)
 b=witnesses(in_flight(f+radius),view)
 inside=lambda x:(x[:,0]>-22)&(x[:,0]<1942)&(x[:,1]>-22)&(x[:,1]<1102)
 good=inside(a)|inside(b)
 if not np.any(good):return 2,shutter,0.
 travel=float(np.max(np.linalg.norm((a-b)[good],axis=1)))*k
 n=max(2,min(13,math.ceil(travel/1.54)))
 used=min(shutter,shutter*n*1.54/max(.01,travel))
 return n,used,travel
def temporal_bird(frame,f,view=ID,shutter=.28,samples=None):
 # Every temporal sample is independently posed, projected and depth-resolved.
 scale=view.s*in_flight(f).scale*frame.k
 if samples is None:
  samples,shutter,_=exposure(f,view,shutter,frame.k)
 if samples<2 or shutter==0:return BirdImage(in_flight(f),frame,view,1.56).plate
 layers=[]
 for i in range(samples):
  time=f+((i+.5)/samples-.5)*shutter
  body=in_flight(time)
  lod=4.1 if f<FIRST_WIDE else (2.1 if f<2341 else 4.7 if f<2404 else 9.)
  density=2. if scale<1.73 else 1.5 if scale<4 else 1.25
  img=BirdImage(body,frame,view,ss=density,level=lod).plate
  if img is not None:layers.append(img)
 if not layers:return None
 l=min(round(x.x*frame.k) for x in layers)
 t=min(round(x.y*frame.k) for x in layers)
 r=max(round(x.x*frame.k)+x.w for x in layers)
 b=max(round(x.y*frame.k)+x.h for x in layers)
 accum=np.zeros((b-t,r-l,4),np.uint16)
 for item in layers:
  x=round(item.x*frame.k)-l;y=round(item.y*frame.k)-t
  dst=accum[y:y+item.h,x:x+item.w]
  cv.add(dst,item.data,dst=dst,dtype=cv.CV_16U)
 output=cv.convertScaleAbs(accum,alpha=1/samples)
 return Plate(output,l/frame.k,t/frame.k,frame.k)
@lru_cache(maxsize=5)
def release_ink(width,view):
 h=round(width*9/16);k=width/1920
 x=(np.arange(width,dtype='f')[None,:]+.5)/k
 y=(np.arange(h,dtype='f')[:,None]+.5)/k
 q=jittered(width,h,122,k)
 cx,cy=view(*gauze_anchor(2173))
 scale=view.s/2.6
 t=2173+(x-cx)/(34*scale)+(y-cy)/(149*scale)+.77*np.sin((y-cy)*.024)+.76*q
 return Field(np.ascontiguousarray(t,np.float32))
def backlight(frame,f,view,layer):
 # Cast the posed bird back onto the moving cloth while its body separates.
 # The penumbra widens as the two planes separate. No dark paint falls beyond the leech.
 if not 2176<f<2215:return
 a=ease(f,2176,2188)*ease(f,2215,2194)
 if a<.006:return
 pressure=move(f,2175,2218,1.08)
 dx=(2.72+17.9*pressure)*view.s
 dy=(3.91+27.1*pressure)*view.s
 k=frame.k
 blur=(1.03+10.7*pressure)*k*view.s
 alpha=layer.data[:,:,3]
 # Work in the projection of the shadow only, leaving the full sky and sea untouched.
 w=layer.w;h=layer.h
 l=layer.x*k+dx*k;r=layer.y*k+dy*k
 margin=round(blur*3)+2
 x0=max(0,math.floor(l)-margin);x1=min(frame.w,math.ceil(l)+w+margin)
 y0=max(0,math.floor(r)-margin);y1=min(frame.h,math.ceil(r)+h+margin)
 if x1<=x0 or y1<=y0:return
 area=(x1-x0,y1-y0)
 shrink=min(1.,3./max(.1,blur))
 mat=np.array([[shrink,0,(l-x0)*shrink],[0,shrink,(r-y0)*shrink]],dtype=np.float32)
 small=(max(1,round(area[0]*shrink)),max(1,round(area[1]*shrink)))
 patch=cv.warpAffine(alpha,mat,small,flags=cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
 shade=cv.GaussianBlur(patch,(0,0),max(.31,blur*shrink),borderType=cv.BORDER_CONSTANT)
 shade=cv.resize(shade,area,interpolation=cv.INTER_LINEAR) if area!=small else shade
 base=Frame(frame.w)
 base.mesh('main2',sail_mesh('main',f),view@ship(f))
 coverage=base.pix[y0:y1,x0:x1,3]
 ink=cv.multiply(shade,coverage,scale=.48*a/255.,dtype=cv.CV_8U)
 shadow=np.empty((*ink.shape,4),np.uint8)
 shadow[:,:,3]=ink
 shadow[:,:,0]=cv.convertScaleAbs(ink,alpha=.16)
 shadow[:,:,1]=cv.convertScaleAbs(ink,alpha=.047)
 shadow[:,:,2]=cv.convertScaleAbs(ink,alpha=.21)
 Plate(shadow,x0/k,y0/k,k).draw(frame.c)
def turning(frame,f,view=DETAIL):
 # Stay locked to the scene. The boat, drawing and bird supply all the movement.
 if f<2157:
  broad(frame,f,view)
  return
 broad(frame,f,view,bird=False)
 if f<2194:
  old=Frame(frame.w)
  old.mesh('mark',sail_mesh('main',f),view@ship(f))
  frame.reveal(old.resolve(),release_ink(frame.w,view),f,soft=.85,invert=True)
 if f>=2157:
  q=temporal_bird(frame,f,view,shutter=.24)
  if q is not None:
   backlight(frame,f,view,q)
   if f<2194:frame.reveal(q,release_ink(frame.w,view),f,soft=.85,band=1.6,density=.06)
   else:frame.draw(q)
 # Grains caught in the first downstroke fall back onto the painted canvas.
 for j in range(5):
  start=2166+j*4.08
  x,y=view(*gauze_anchor(start))
  point=(x-214+j*108,y+6-39*sin(j*1.6))
  burst(frame.c,f,start,point,13,328+j,9.73,-98+j*4,50,3.11,21,(SALT,CREAM,0xffcb70),.63,.88)
def beat_reference():
 for f in [2156,2169,2174,2183,2193,2200,2212,2227,2229,2250,2270,2290,2310,2332,2355,2374,2396,2416,2428,2443,2457,2472,2481,2496,2506]:
  body=in_flight(f)
  p=DETAIL if f<FIRST_WIDE else ID
  nets=list(body.scene(p))
  points=np.vstack([n.reshape(-1,6) for k,n in nets])
  print(f,tuple(round(v) for v in p(body.x,body.y)),tuple(np.round([body.scale,body.yaw,body.wing],1)),*[int(z) for z in [points[:,0].min(),points[:,1].min(),points[:,0].max(),points[:,1].max()]])


SOLID='M-42 23Q-12 -1 -13 -43Q-13 -45 -11 -44L-6 -45Q28 -26 43 12C14 6 -10 18 -42 23Z'
def logo_pose(f):
 word,tx,mx,w,_,_=geometry()
 b=nibparts()[2]
 def center(x,y,width,angle=0.):
  return Pose.pinned(b.centerX(),b.centerY(),(x,y),width/b.width(),angle)
 matched=ship(min(2476,f))@Pose(-35,-250,8.4,1.2)
 aligned=center(960,540,799,-2.1)
 if f<=2489:return Pose.interpolate(matched,aligned,move(f,2451,2489,1.62))
 # The painted form tightens in two unequal impulses out of the guitar fill.
 if f<=2526:
  t=move(f,2489,2526,1.89)
  return center(960,540+9*sin(t*pi),799*(246/799)**t,-2.1+2.1*t+3.46*sin(pi*t))
 u=move(f,2527,2566,2.1)
 wt=246*(w/246)**u-4*rising(f,2550,16)
 shift=move(f,2542,2583,1.74)
 return center(960+(SIGN_X-960+mx)*shift,540,wt,-2.44*sin(u*pi))
def unionmark():
 p=sk.Path()
 p.addPath(path(SOLID));p.addPath(nibparts()[1])
 return p
@lru_cache(maxsize=3)
def pureword():
 word,tx,mx,w,_,_=geometry()
 firsti=word.select('i')
 dotpart=firsti.trace(contour=1)
 dotpart.close()
 rest=sk.Op(word.path,dotpart,sk.PathOp.kDifference_PathOp)
 b=dotpart.computeTightBounds()
 return rest,dotpart,b.centerX(),b.centerY(),b.width(),SIGN_X+tx
def wordflight(frame,f):
 c=frame.c
 if f>=LOCK:
  brand(c)
  return
 p=logo_pose(f)
 w,ball,bx,by,bw,x=pureword()
 if f>=2562:
  rise=out(f,2562,2600,2.77)
  # Reveal the complete name at once, leaving the first i ready to receive its dot.
  with saved(c,x+48*(1-rise),540+4*(1-rise)):
   fill(c,w,CARBON,ease(f,2562,2586))
 # The upper intersection mirrors the split of the working motion handle.
 if f>=2571:
  mark(c,SIGN_X+geometry()[2],540,geometry()[3],SALMON) if f>=2583 else None
  if f<2583:
   with p.save(c):
    fill(c,nibparts()[0],SALMON);fill(c,nibparts()[1],SALMON)
 else:
  with p.save(c):
   fill(c,SOLID,SALMON);fill(c,nibparts()[1],SALMON)
   v=move(f,2538,2569,1.38)
   if v>0:
    fill(c,[(-11,-44),(-6,-45),pblend((-6,-45),(4,-6),v),pblend((-11,-44),(-2,-5),v)],SALT)
    tap=ease(f,2563,2571)
    if tap>0:dot(c,1,-4,8.35*tap,SALT)
 if f>=2537:
  target=(x+bx,540+by)
  home=logo_pose(2571)(1,-4)
  if f<2571:
   u=phase(f,2537,2571)
   a=ease(f,2537,2552)
   start=p(-8.5,-47)
   finish=p(1,-4)
   t=phase(f,2554,2571)**1.43
   y=mix(start[1]-59*(1-ease(f,2537,2556)),finish[1],t)
   x0=mix(start[0],finish[0],t)
   r=4.46+1.83*sin(u*pi)
   dot(c,x0,y,r,CARBON,a)
  else:
   v=phase(f,2571,LOCK)
   x0,y=curve(home,(mix(home[0],target[0],.46),438),target,v)
   u=1+.22*(1-ease(f,2572,2594))
   with saved(c,x0,y,u):
    c.translate(-bx,-by);fill(c,ball,CARBON)
def projected_tip(f):
 # Distal tip of the right-hand feather, on the bird's left as it banks west.
 body=in_flight(f)
 pos,u,v=body.wing_net(-1)
 point=np.array([np.interp(24.2,v[:,0],[np.interp(117,u[0],row) for row in pos[:,:,k]]) for k in range(3)])
 x,y,z=point@body.basis()
 zscale=body.scale/(1-body.scale*z/2350)
 return body.x+x*zscale,body.y-y*zscale
def wave_coords(w):
 k=w/1920;h=round(w*9/16)
 x=(np.arange(w,dtype='f')[None,:]+.5)/k
 y=(np.arange(h,dtype='f')[:,None]+.5)/k
 return k,h,x,y
@lru_cache(maxsize=3)
def wingfield(w):
 # The wake follows actual vane samples at 2410 and 2420.
 # The transition preserves the look of the open dry brush at the head of the film.
 k,h,x,y=wave_coords(w)
 x0,y0=projected_tip(2410)
 a=x-x0;b=y-y0
 g=np.random.default_rng(7630)
 ty=np.dstack((np.broadcast_to(x*k,(h,w)).astype('f'),np.broadcast_to(y*k,(h,w)).astype('f')))
 ty[:,:,1]+=k*(24*np.sin((x+y*.6)*.0031)+.00013*(x-x0)**2-.045*(x-x0))
 def tooth(freq,band):
  grain=g.normal(0,1,(band,freq)).astype('f')
  grid=cv.resize(grain,(w,h),interpolation=cv.INTER_CUBIC)
  return cv.remap(grid,ty,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REFLECT_101)
 fibre=tooth(4,79)*.83+tooth(14,266)*.44+tooth(31,734)*.34
 tip1,tip2=projected_tip(2419)
 def point(t,xo,yo):
  i=x-xo;j=y-yo
  u=i-.107*j-54*np.sin(j*.0063)
  d=(np.sqrt(12.96+1.79*np.maximum(0,-u))-3.6)/.895
  stream=np.where(j<0,j/33,j/55)
  return t+np.hypot(stream,d+np.maximum(0,u)/56.)
 primary=point(0,x0,y0)
 secondary=point(9,tip1,tip2)
 v=np.minimum(primary,secondary)
 jag=jittered(w,h,518,k)*.54+.48*np.sin(y*.019+x*.004)
 t=v+3+np.minimum(v*.13,1.)*(jag+fibre)
 return Field(np.ascontiguousarray(t,'f'))
@lru_cache(maxsize=3)
def advancing(width):
 # Screen-space plate, one sample per pixel, including the last row and column.
 return Field(-wingfield(width).values)
def handoff(frame,f):
 import tips
 c=frame.c
 frame.clear(SALT)
 if f>=LOCK:brand(c);return
 if f>=2536:
  wordflight(frame,f)
  return
 p=logo_pose(f)
 if f<2501:
  shot=Frame(frame.w)
  broad(shot,f,bird=False)
  picture=shot.resolve()
  with saved(c,clip=p.map(unionmark())):
   picture.draw(c)
  if f>2472:
   with p.save(c):fill(c,unionmark(),SALMON,ease(f,2472,2500))
  # The world falls outside the boat as the edge advances. The shape stays readable under the wing.
  field=wingfield(frame.w)
  # Three white fibers pull out of the primary feathers first. Once
  # attached, let the old paint sweep catch up and continue unchanged.
  frame.trace(picture.data,advancing(frame.w),2407-f+tips.wick_delay(f),soft=.85)
  tips.paint(c,f)
  frame.reveal('dry',field,f-2420,p,level=9,band=3.1,density=.14)
  frame.reveal('full',field,f-2420,p,level=9,band=3.1,density=.13)
 else:
  # Recover the dry fingerprint of the opening before the ink sets into the measured vector mark.
  q=ease(f,2501,2529)
  with p.save(c):fill(c,unionmark(),SALMON)
  if q<1:
   for key in ('dry','full'):
    frame.track(key,logo_pose,f,1-q,level=7.7,shutter=.21)
 if f<2502:
  bird=temporal_bird(frame,f,ID,shutter=.23)
  if bird is not None:frame.draw(bird)
def fly(frame,f):
 if f<2126:
  loopshown(frame,f);oceanwipe(frame,f)
 elif f<FIRST_WIDE:turning(frame,f)
 elif f<2396:
  broad(frame,f,bird=False)
  bird=temporal_bird(frame,f)
  if bird is not None:frame.draw(bird)
 else:handoff(frame,f)
if __name__=='__main__':
 from design import plan,sheet
 if '--proof' in sys.argv:
  plan('flight')
  sheet('seal',[2458,2476,2480,2488,2491,2502,2512,2518,2528,2534,2542,2554,2561,2569,2571,2577,2589,2597,2608,2611],464,4,[2480,2512,2577,2611])
 else:beat_reference()

