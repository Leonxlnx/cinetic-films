"""The chosen sample, the persistent article and a printed batch of stripes."""
from places import *

def bit(f):
 return move(f,1856,1883,1.51)
def move_title(c,i,f,col):
 # 'the' is present in all four phrases. Anchor it to the last perfect
 # exposure of the preceding sentence, then move toward its new center.
 t0=[1883,1966,2049][i]
 t1=[1899,1982,2065][i]
 g=claim(i)
 if f>=t1:return g.ink(c,960,Y_TITLE,col)
 last=display(P13,146,449,-.021) if i==0 else claim(i-1)
 px,py=last.piece('the').anchor()
 p=g.piece('the');qx,qy=p.anchor()
 u=move(f,t0,t1,1.37)
 z=blend(last.size/g.size,1,u)
 x=960+(px-qx*z)*(1-u)
 y=Y_TITLE+(py-qy*z-(25 if i==0 else 0))*(1-u)
 with local(c,x,y,z):
  if i==2:
   colorpath(c,g.p,col)
   return
  colorpath(c,p.path,col)
  for word in [('site,',),('ticket',),('and','sign.')][i]:
   part=g.piece(word)
   l,t,r,b=part.ink
   start=t0;size=[14,14,14][i]
   a=openup(f,start,start+size,2.1)
   if a<=0:continue
   ahead=word!='and'
   l0=l-6 if ahead else r+6-(r-l+12)*a
   r0=l-6+(r-l+12)*a if ahead else r+6
   with clip(c,(l0,t-6,r0,b+6)):
    dx=(-1 if ahead else 1)*(1-a)*39
    with local(c,dx,0):colorpath(c,part.path,col,blur=(1-a)*3.1)
def title(c,i,f,pair,late=False):
 col=pair.ink if i==1 else (BERRY if i==0 else DUSK)
 if late:claim(3).ink(c,960,Y_TITLE,col)
 else:move_title(c,i,f,col)

def header_transfer(c,f):
 # Hold on the named project as the editor gives way to the site navigation.
 u=move(f,1860,1883,1.58)
 toolbar(c,f,dy=-112*u,mode='Linked uses')
 if u>0:
  with clip(c,(0,109*(1-u),1920,141)):
   with local(c,0,131*(1-u)):menu(c,move(f,1864,1959,1.44))

def menu_print(c,f,pair,late=False):
 # This is the lower part of the site hero. Only its negative space and
 # the shift of the prints are animated. The date has its own fixed plate.
 u=move(f,1864,1959,1.44)
 k=move(f,1866,1898,1.41)
 v=move(f,1875,1912,1.39)
 if late:u=move(f,2266,2335,1.38);k=v=1
 if k>0:
  x=blend(362,-115+100*u,k)
  y=blend(864,733,k)
  z=blend(1558,2021-106*u,k)
  h=blend(864,609,k)
  with clip(c,(0,144,1920,1081)):
   print_o(c,x,y,437*k,BOOK,CORN,BERRY,1-u)
   print_o(c,z,h,437*k,POOL,IRIS,PERI,u)
 for text,x,align in [(GALLERY,527,0),('11 am to 5 pm',1393,1)]:
  with clip(c,(515,837,1405,981)):
   inline(c,text,55,x,898+115*(1-v),pair.ink,493,-.017,align=align,a=s(v,.11,.49))
 a=move(f,1868,1901,1.4)
 line(c,960-433*a,823,960+433*a,823,pair.ink,2.5,a)
def preview_release(c,f):
 u=bit(f)
 canvas(c,change(SURFACE,BOOK,move(f,1858,1883)))
 if f<1883:
  for i in range(3):branch(c,f,i)
  for i,x in enumerate(XX):destination(c,f,x,i)
  link_copy(c,f,TEXT)
  header_transfer(c,f)
 else:
  menu(c,move(f,1864,1959,1.44))
  title(c,0,f,PAPER)
 x=blend(593,-6,u)
 y=blend(423,445,u)
 b=blend(607,1087,u)
 m=capsule(box(x,y,1920-x,b),1,76*(1-u))
 colorpath(c,m,PAPER.field)
 menu_print(c,f,PAPER)
 # The same token that was selected on the previous beat.
 zoom=blend(.566*141/144,1,u)
 tx=960+36*(1-u)
 ty=blend(515,Y_DATE,u)
 if f<1881:
  u2=1-move(f,1858,1881)
  edge=tx-date_title().w*.5*zoom
  glyph_link(c,edge-63,ty,1,z=1.23*u2)
 date_title().ink(c,tx,ty,BLANC,z=zoom)

def admit(c,f,pair=PAPER,late=False):
 a=move(f,1946,1976,1.58)
 b=move(f,1954,1975,1.54)
 phase=move(f,1956,2045)
 end=move(f,2037,2067,1.49)
 if late:a=b=1;phase=move(f,2315,2365);end=0
 if a<1:
  with save(c):
   menu_print(c,f,pair)
 # The round stock is trimmed down to side stubs.
 lw=318*a
 if a:
  block(c,0,0,lw,1080,CORN)
  block(c,1920-lw,0,1920,1080,DUSK)
  with clip(c,(0,0,lw,1080)):
   slot(c,159,407,112,-1,CORN,BERRY,phase)
   entry=move(f,1955,1989,1.36) if not late else 1
   write(c,'Admit one',49,159,636-38*(1-entry),BERRY,498,-.019,a=entry)
  with clip(c,(1920-lw,0,1920,1080)):
   if end<=0:print_bars(c,f,late)
   write(c,'KH 0516',44,1764,943+54*end,BOOK,482,-.009,num=True,a=1-end)
 if b>0:
  with clip(c,(0,0,1920,1080*b)):
   perf(c,318,0,1080,DUSK,BOOK)
   perf(c,1602,0,1080,BOOK,BOOK)
  for x in (0,1920):disk(c,x,540,46*b,BOOK)
def inner(c,f,pair=PAPER,late=False):
 a=move(f,1946,1979,1.41)
 if late:a=1
 line(c,960-508*a,434,960+508*a,434,pair.ink,3,a)
 line(c,960-508*a,853,960+508*a,853,pair.ink,3,a)
 write(c,GALLERY,58,452,956,pair.ink,492,-.021,0,a=a)
 write(c,'11 am to 5 pm',58,1468,956,pair.ink,492,-.021,1,a=a)
def slices():
 # The serial marks are a non-scanning original decorative print. Their
 # different lengths become horizontal sections of the entrance arrow.
 return [5,2,3,7,2,4,9,6,6,5,11,4,3,7,9,4,7,2,5,11,3,4,9,13,4,6,2,7,5,8,2,14,5,4,3,6,4,8,3,6,12,4,3,7,8,13,7,4,7]
@lru_cache(maxsize=1)
def interval_list():
 seq=slices();total=sum(seq);out=[]
 # Allocate complete printed strokes to each flank. A stroke can gain
 # height, but never split into a sliver where the shaft meets the head.
 # Within each flank the original line weights keep their proportions.
 weights=seq[::2]
 knots=(0,4,9,12,15,22,len(weights))
 corners=(-46.,-32.,-10.,0.,10.,32.,46.)
 total_before=[sum(weights[:n]) for n in knots]
 def flank(q):
  return float(np.interp(q,total_before,corners))
 old_y=126.
 front=0
 for i,j in enumerate(seq):
  end=old_y+705*j/total
  w=153*(1 if i%5 else .88)
  if i%2==0:
   out.append((1765-w/2,1765+w/2,old_y,end,flank(front),flank(front+j)))
   front+=j
  old_y=end
 return out
def print_bars(c,f,late):
 for j,(l,r,t,b,a,z) in enumerate(interval_list()):
  p=1 if late else move(f,1950+j*.97,1968+j*.97,1.47)
  if p>0:block(c,l,t,r,t+(b-t)*p,BOOK)
def bounds_arrow(y,outer=None):
 if outer==None:outer=abs(y)>10
 k=abs(y)
 if k>=32:left=5-(46-k)
 elif outer:left=14-(k-10)*23/22
 else:left=-48
 return left,52-47/46*k
def make_arrow(c,f,alpha=None,pair=PAPER):
 if alpha is None:alpha=move(f,2037,2067,1.49)
 u=alpha
 if u>=1:return right_arrow(c,f,pair)
 scale=2.86
 total=len(interval_list())
 for j,(l,r,t,b,a,z) in enumerate(interval_list()):
  outer=abs((a+z)*.5)>10
  lo,hi=bounds_arrow(a,outer)
  ll,hh=bounds_arrow(z,outer)
  x0=lambda x:blend(l,1684+x*scale,u)
  x1=lambda x:blend(r,1684+x*scale,u)
  top=blend(t,675+a*scale,u)-.65*move(u,.82,1)
  bt=blend(b,675+z*scale,u)+.65*move(u,.82,1)
  p=path((x0(lo),top),(x1(hi),top),(x1(hh),bt),(x0(ll),bt))
  colorpath(c,p,change(BOOK,BLANC,u))
def right_arrow(c,f,pair=PAPER,late=False):
 u=move(f,2067,2104,1.46) if not late else move(f,2365,2411,1.36)
 arrow(c,1684+18*hump(f,2067,2107),675,pair.ink,2.86+.15*u,0,1)
def pass_in(c,f,pair=PAPER,late=False):
 # The article holds its precise bounds just as the stock turns over.
 u=move(f,1948,1978,1.38) if not late else 1
 if f<1966 and not late:
  canvas(c,BOOK)
  menu(c,1)
  block(c,0,445,1920,1081,pair.field)
  title(c,0,f,pair)
 else:
  canvas(c,pair.field)
  lettering_lock(c,960,103,63,pair.ink,pair.field,move(f,1956,2048)*.6)
  title(c,1,f,pair,late)
 admit(c,f,pair,late)
 if not late and u<1 and f>=1966:
  with clip(c,(318,0,1602,1082)):
   block(c,318,424,1602,1081,pair.field)
   if f<1968:block(c,318,868,1602,1081,pair.field)
 if f>=1966 or late:inner(c,f,pair,late)
 date_title().ink(c,960,Y_DATE,pair.ink)
def entrance_mark(c,x,y,size,ink,bg,variant=0,phase=0):
 with local(c,x,y,size/100):
  if variant==0:
   colorpath(c,arch(0,-46,78,43),ink)
   colorpath(c,arch(0,-33,54,44),bg)
   inner=path((0,-26),(22,-33),(22,42),(0,36))
   colorpath(c,inner,ink)
   disk(c,6,11,2.5,bg)
  elif variant==1:
   p=path((-38,39),(-38,-45),(34,-45),(34,39),(23,39),(23,-34),(-26,-34),(-26,39))
   colorpath(c,p,ink)
   colorpath(c,path((-18,-27),(13,-20),(13,48),(-18,37)),ink)
   disk(c,6,12,2.44,bg)
  elif variant==2:
   exhibition_mark(c,0,0,92,ink,bg,.8*phase)
  elif variant==3:
   for j in range(3):colorpath(c,arch(-33+j*33,-32-(j%2)*12,30,43),ink)
   colorpath(c,arch(0,-19,14,47),bg)
def signproof(c,f,pair=PAPER,late=False,variant=0):
 u=move(f,2040,2120)
 if late:u=move(f,2351,2418)
 canvas(c,PEAR)
 block(c,0,460,1920,1082,pair.field)
 lettering_lock(c,960,92,59,DUSK,PEAR,1-u*.58)
 right_arrow(c,f,pair,late)
 inline(c,'Entrance',59,1686,936,pair.ink,487,-.023,body=57)
 inline(c,GALLERY,57,960,936,pair.ink,493,-.017)
 entrance_mark(c,241,675,317,pair.ink,pair.field,variant,u)
 inline(c,'Studios',57,241,936,pair.ink,489,-.021)
 title(c,2,f,pair,late)
 date_title().ink(c,960,Y_DATE,pair.ink)
def first(c,f):
 if f<1856:assign(c,f)
 elif f<1948:preview_release(c,f)
 elif f<2038:pass_in(c,f)
 else:signproof(c,2087,variant=f%4)

def tooth(c,f,pair):
 # The warm plate becomes the left stamp while the cool one retracts
 # into the first punch. Both are above the stock, so no cutoff on the way.
 a=move(f,1946,1966,1.42)
 phase=move(f,1956,2045)
 u=move(f,1864,1959,1.44)
 x=blend(-115+100*u,159,a);y=blend(733,407,a)
 r=blend(437,112,a)
 with local(c,x,y,r/100):
  disk(c,0,0,100,CORN)
  with clip(c,sk.Path().addCircle(0,0,99.9)):
   for i in range(-5,6):
    z=(i+.07)*19
    angle=blend(17+44*(1-u),-21-61*phase,a)
    with local(c,rot=angle):
     w=blend(9.4,10,a)
     l=blend(z-36,z-5,a)
     r0=blend(z+69,z-5,a)
     m=blend(z-61,z-5,a)
     e=blend(z+33,z-5,a)
     p=path((l,-120),(r0,-8,m,43,e,128),
        (e+w,128),(m+w,43,r0+w,-8,l+w,-120))
     colorpath(c,p,BERRY if i%2==0 else glide(BOOK,BERRY,a))
  disk(c,0,0,38-2*a,glide(BOOK,BERRY,a))
 x=blend(2021-106*u,1602,a);y=blend(609,0,a)
 r=blend(437,44,a)
 print_o(c,x,y,r,glide(POOL,BOOK,a),glide(IRIS,BOOK,a),glide(PERI,BOOK,a),u)
def stock(c,f,pair=PAPER,late=False):
 u=move(f,1946,1966,1.42) if not late else 1
 v=move(f,1946,1959,1.48) if not late else 1
 a=move(f,1948,1976,1.42) if not late else 1
 edge=move(f,1954,1973,1.42) if not late else 1
 b=move(f,1952,1974,1.51) if not late else 1
 cpl=pair.ink
 if f<1966 and not late:
  canvas(c,BOOK)
  block(c,0,445,1920,1081,pair.field)
  with local(c,0,-160*v):menu(c,1,False,False)
  line(c,56+1808*v,141,1864,141,BERRY,2.4,.62*(1-v))
  lettering_lock(c,330+630*u,74+29*u,63,BERRY,BOOK,.83*(1-u))
  title(c,0,f,pair)
 else:
  canvas(c,pair.field)
  phase=move(f,1956,2045) if not late else move(f,2315,2365)
  lettering_lock(c,960,103,63,pair.ink,pair.field,.6*phase)
  title(c,1,f,pair,late)
 l=527-75*a;h=898+58*a
 col=blend(55,58,a)
 with local(c,l,h,col/55):inline(c,GALLERY,55,0,0,cpl,493,-.017,0)
 with local(c,1920-l,h,col/55):inline(c,'11 am to 5 pm',55,0,0,cpl,493,-.017,1)
 line(c,l,823+30*a,1920-l,823+30*a,cpl,2.5+.5*a)
 if f>=1966 or late:
  q=move(f,1965,1987,1.44) if not late else 1
  line(c,960-508*q,434,960+508*q,434,cpl,3,q)
 # The two plates are trimmed into the outer stubs.
 lw=318*u
 if lw>0:
  block(c,0,0,lw,1080,CORN)
  block(c,1920-lw,0,1920,1080,DUSK)
  with clip(c,(1920-lw,0,1920,1080)):
   print_bars(c,f,late)
   p=move(f,1978,1998,1.46) if not late else 1
   write(c,'KH 0516',44,1764,943+49*(1-p),BOOK,482,-.009,num=True,a=p)
 if u<1:tooth(c,f,pair)
 else:
  pin=move(f,1956,2045) if not late else move(f,2315,2365)
  slot(c,159,407,112,-1,CORN,BERRY,pin)
  enter=move(f,1965,1986,1.42) if not late else 1
  write(c,'Admit one',49,159,636-38*(1-enter),BERRY,498,-.019,a=enter)
  for x,col in ((318,DUSK),(1602,BOOK)):
   rise=move(f,1964,1986,1.45) if not late else 1
   with clip(c,(0,0,1920,1080*rise)):
    for y0 in range(73,1026,32):block(c,x-3,y0,x+3,y0+16,col)
   disk(c,x,0,44*(1 if x==1602 else enter),BOOK)
   disk(c,x,1080,44*rise,BOOK)
  for x in (0,1920):disk(c,x,540,46*edge,BOOK)
 date_title().ink(c,960,Y_DATE,cpl)


def new_door(c,f,pair=PAPER):
 u=move(f,2037,2056,1.47)
 g=move(f,2040,2055,1.37)
 finish=move(f,2051,2067,1.43)
 turn=move(f,2058,2076,1.38)
 with local(c,blend(159,241,u),blend(407,675,u),blend(1.12,3.17,u)):
  n=blend(100,0,g)
  l=blend(-100,-38,u);r=blend(100,34,u)
  top=blend(-100,-45,u);b=blend(100,39,u)
  wall=box(l,top,r,b,n)
  colorpath(c,wall,glide(CORN,BLANC,g))
  with clip(c,wall):
   if finish<1:
    for i in range(-6,7):
     z=(i+.07)*19
     with local(c,rot=blend(-21-61*move(f,1956,2045),0,g)):
      w=5*(1-finish)
      block(c,z-w,-110,z+w,110,glide(BERRY,pair.field,g))
   x1=blend(-36,-26,g);x2=blend(36,23,g)
   y1=blend(-36,-34,g);y2=blend(36,41,g)
   opening=box(x1,y1,x2,y2,36*(1-g))
   colorpath(c,opening,glide(BERRY,pair.field,g))
  if turn>0:
   p=path((-18,-27),(-18+31*turn,-27+7*turn),(-18+31*turn,37+11*turn),(-18,37))
   colorpath(c,p,BLANC)
   disk(c,-18+24*turn,12,2.44*turn,pair.field)
def entering(c,f,pair=PAPER):
 # Opposed shoulders draw back and take the punched edges with them. The torn
 # right strip has the exact area and contour inventory of the eventual arrow.
 u=move(f,2037,2054,1.35)
 v=move(f,2042,2065,1.51)
 leave=1-move(f,2036,2048,1.37)
 header=move(f,2049,2071,1.37)
 canvas(c,pair.field)
 if f<2049:
  lettering_lock(c,960,103,63,BLANC,pair.field,.6*move(f,1956,2045))
  title(c,1,f,pair)
 else:
  block(c,0,0,1920,460,PEAR)
  with local(c,960,92+11*(1-header),blend(1.06779661,1,header)):
   lettering_lock(c,0,0,59,DUSK,PEAR,blend(.6,1-.58*move(f,2040,2120),header))
  title(c,2,f,pair)
 if leave>0:
  for y in (434,853):
   line(c,960-508*leave,y,960+508*leave,y,pair.ink,3,leave)
  with clip(c,(962,905,1480,1007)):
   with local(c,1468,956+112*(1-leave),58/55):
    inline(c,'11 am to 5 pm',55,0,0,pair.ink,493,-.017,1)
 # The venue remains aligned with the previous ticket as its baseline recenters.
 y=move(f,2043,2071,1.52)
 with local(c,blend(452,960,y),956-20*y,(58-y)/55):
  inline(c,GALLERY,55,0,0,pair.ink,493,-.017,.5*y)
 ll=318*(1-u)
 block(c,0,0,ll,1081,CORN)
 # The first stroke of the code stays dark-backed until it reaches the pink.
 dr=move(f,2057,2067,1.52)
 right0=1602+318*dr
 if dr<1:
  block(c,right0,0,1920,1081,DUSK)
 if leave>0:
  for xx,col in ((ll,DUSK),(right0,BOOK)):
   for y0 in range(73,1026,32):block(c,xx-3,y0,xx+3,y0+16*leave,col,a=leave)
   for yy in (0,1080):disk(c,xx,yy,44*leave,BOOK)
  for x in (0,1920):disk(c,x,540,46*leave,BOOK)
  with clip(c,(0,588,max(0,ll),731)):
   write(c,'Admit one',49,159-90*(1-leave),636+118*(1-leave),BERRY,498,-.019,a=leave)
  with clip(c,(1605,884,1920,1002)):
   write(c,'KH 0516',44,1764,943+(1-leave)*98,BOOK,482,-.009,num=True)
 new_door(c,f,pair)
 make_arrow(c,f,pair=pair)
 speed=move(f,2050,2074,1.37)
 if speed>0:
  with clip(c,(40,869,1880,994)):
   inline(c,'Studios',57,241,936+141*(1-speed),pair.ink,489,-.021,a=s(speed,.41,.73))
   inline(c,'Entrance',59,1686,936+141*(1-speed),pair.ink,487,-.023,body=57,a=s(speed,.41,.73))
 date_title().ink(c,960,Y_DATE,pair.ink)
def contexts(c,f):
 if f<1856:assign(c,f)
 elif f<1946:preview_release(c,f)
 elif f<2037:stock(c,f)
 else:entering(c,f)

