"""The result in three compositions. The shared date always has the same ink origin."""
from uses import *
Y_TITLE=296
Y_DATE=675
@lru_cache(maxsize=1)
def date_title():return display(DATE,144,475,-.02)
@lru_cache(maxsize=16)
def claim(i):
 word,sz=[(P14,180),(P15,180),(P16,174),(P18,116)][i]
 return display(word,sz,448,-.023)
def arrow(c,x,y,v,z=1,angle=0,style=0):
 with local(c,x,y,z,rot=angle):
  if style==0:
   p=path((-46,-6),(25,-6),(-1,-32),(7,-40),(47,0),(7,40),(-1,32),(25,6),(-46,6))
  if style==1:
   p=path((-48,-10),(14,-10),(-9,-32),(5,-46),(52,0),(5,46),(-9,32),(14,10),(-48,10))
  colorpath(c,p,v)
def print_o(c,x,y,r,bg,fg,accent,phase=0,count=5):
 with local(c,x,y,r/100):
  disk(c,0,0,100,fg)
  with clip(c,sk.Path().addCircle(0,0,99.9)):
   for i in range(-count,count+1):
    z=(i+.07)*95/count
    # The grooves of the mark become a two-ink, rotating linocut.
    with local(c,rot=17+44*phase):
     p=path((z-36,-120),(z+69,-8,z-61,43,z+33,128),
        (z+33+47/count,128),(z-61+47/count,43,z+69+47/count,-8,z-36+47/count,-120))
     colorpath(c,p,accent if i%2==0 else bg)
  disk(c,0,0,38,bg)
def slot(c,x,y,r,d,base,accent,phase=0):
 with local(c,x,y,r/100):
  disk(c,0,0,100,base)
  with clip(c,sk.Path().addCircle(0,0,99.9)):
   for i in range(-6,7):
    z=(i+.07)*19
    with local(c,rot=d*(21+61*phase)):
     block(c,z-5,-109,z+5,109,accent)
  disk(c,0,0,36,accent)
def menu(c,phase=0,stamp=True,rule=True):
 if stamp:lettering_lock(c,330,74,63,BERRY,BOOK,phase*.83)
 for t,x in [('Visit',1051),('Artists',1256),('Map',1451)]:
  inline(c,t,42,x,74,BERRY,466,-.021)
 inline(c,'Plan a visit',42,1704,74,BERRY,536,-.021)
 arrow(c,1848,74,BERRY,.42,-45)
 if rule:line(c,56,141,1864,141,BERRY,2.4,.62)
def place_site(c,f,pair=PAPER,late=False):
 u=move(f,1864,1959,1.44)
 if late:u=move(f,2266,2335,1.38)
 canvas(c,BOOK)
 menu(c,u)
 block(c,0,445,1920,1081,pair.field)
 # The two incised gallery prints just inside the first fold.
 for d,x in [(-1,0),(1,1920)]:
  with clip(c,(0,144,1920,1082)):
   if d<0:print_o(c,x-115+100*u,733,437,BOOK,CORN,BERRY,1-u)
   else:print_o(c,x+101-128*u,609,437,POOL,IRIS,PERI,u)
 for text,x,align in [(GALLERY,527,0),('11 am to 5 pm',1393,1)]:
  write(c,text,55,x,898,pair.ink,493,-.017,align=align)
 line(c,527,823,1393,823,pair.ink,2.5)
def codeticks(c,x,y,w,h,top=1,ink=BOOK):
 # A non-scanning decorative print for the ticket.
 seq=[5,2,3,7,2,4,9,6,6,5,11,4,3,7,9,4,7,2,5,11,3,4,9,13,4,6,2,7,5,8,2,14,5,4,3,6,4,8,3,6,12,4,3,7,8,13,7,4,7]
 total=sum(seq)
 pos=0
 for i,j in enumerate(seq):
  end=pos+h*j/total
  scale=1 if i%5 else .88
  if i%2==0:
   block(c,x-w*.5*scale,y+pos,x+w*.5*scale,y+end,ink)
  pos=end
def perf(c,x,y,h,c1,c2):
 for y0 in range(int(y+73),int(y+h-54),32):
  block(c,x-3,y0,x+3,y0+16,c1)
 disk(c,x,y,44,c2)
 disk(c,x,y+h,44,c2)
def stub(c,f,pair=PAPER,late=False):
 u=move(f,1956,2048)
 if late:u=move(f,2315,2365)
 canvas(c,pair.field)
 block(c,0,0,318,1080,CORN)
 block(c,1602,0,1920,1080,DUSK)
 perf(c,318,0,1080,DUSK,BOOK)
 perf(c,1602,0,1080,BOOK,BOOK)
 lettering_lock(c,960,103,63,pair.ink,pair.field,u*.6)
 line(c,452,434,1468,434,pair.ink,3)
 line(c,452,853,1468,853,pair.ink,3)
 write(c,GALLERY,58,452,956,pair.ink,492,-.021,0)
 write(c,'11 am to 5 pm',58,1468,956,pair.ink,492,-.021,1)
 slot(c,159,407,112,-1,CORN,BERRY,u)
 write(c,'Admit one',49,159,636,BERRY,498,-.019)
 codeticks(c,1765,126,153,705)
 write(c,'KH 0516',44,1764,943,BOOK,482,-.009,num=True)
def place_sign(c,f,pair=PAPER,late=False):
 u=move(f,2040,2120)
 if late:u=move(f,2351,2418)
 canvas(c,PEAR)
 # Two directions cut from one sheet of wayfinding color.
 block(c,0,460,1920,1082,pair.field)
 lettering_lock(c,960,92,59,DUSK,PEAR,1-u*.58)
 arrow(c,1684,675,pair.ink,2.87+u*.16,0,1)
 write(c,'Entrance',59,1686,936,pair.ink,487,-.023)
 write(c,GALLERY,57,960,936,pair.ink,489,-.024)
 with local(c,241,675,3.22):
  p=arch(0,-39,76,41)
  colorpath(c,p,pair.ink)
  p=arch(0,-25,49,42.1)
  colorpath(c,p,pair.field)
  colorpath(c,coved(-6,-17,16,42,19,23),pair.ink)
 write(c,'Studios',57,241,936,pair.ink,489,-.021)
def page(c,i,f,pair=PAPER,late=False):
 [place_site,stub,place_sign][i](c,f,pair,late)
 claim(3 if late else i).ink(c,960,Y_TITLE,pair.ink if i==1 else (BERRY if i==0 else DUSK))
 date_title().ink(c,960,Y_DATE,pair.ink)
def studies(c,f):
 i=f%3;late=f>=3
 page(c,i,[1924,2000,2094][i] if not late else [2305,2345,2405][i],OTHER if late else PAPER,late)
