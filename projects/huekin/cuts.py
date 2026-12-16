"""Five scored incisions become the five contours of white.

Each starting shape has the identical control topology and winding order
to its shaped Instrument Sans destination. An overlapping stem in the h
and the counter of the e therefore close without a dissolving edge.
"""
from printshop import *
P10='Want white lettering?'
P11='Pin it.'
P12='The background adjusts.'
P13='Link the pair across'
P14='the site,'
P15='the ticket'
P16='and the sign.'
P17='Change the pink once.'
P18='All three stay readable.'
P19='See you May 16.'
def headline():return display(P10,161,452,-.022)
X0=761.7337490844727
DUSK=0x210f29
@lru_cache(maxsize=32)
def operations(name):
 g=headline()
 glyph=g.piece(name,1 if name=='t' else 0)
 ctrl=[]
 lengths=[]
 for op,pts in glyph.path:
  if op==sk.Path.kClose_Verb:
   lengths.append(0);continue
  ar={sk.Path.kMove_Verb:-1,sk.Path.kLine_Verb:1,sk.Path.kQuad_Verb:2,sk.Path.kCubic_Verb:3}[op]
  ctrl+=[(pt.x(),pt.y()) for pt in pts[-abs(ar):]]
  lengths.append(ar)
 return glyph.ink,tuple(ctrl),tuple(lengths)
def rectform(k,j,xy,bbox):
 x,y=xy
 l,t,r,b=bbox
 dx=(x-l)/(r-l);dy=(y-t)/(b-t)
 # Map the five separate letter shapes back to equally wide incisions.
 if k=='w':
  if j in (0,16):return 0,1
  if j==11:return 1,1
  return dx,float(j>10)
 if k=='h':
  if j<5:return [(0,1),(0,0),(1,0),(1,1),(0,1)][j]
  return .49+.51*dx,dy
 if k=='i':
  return [(0,1),(0,.184),(1,.184),(1,1),(0,1),(0,.184),(0,0),(1,0),(1,.184),(0,.184)][j]
 if k=='t':
  if j<21:
   a=[(.5,1),(.2,1),(0,1),(0,.91),(0,.76),(0,0),(1,0),(1,.76)]
   if j<len(a):return a[j]
   if j<16:return 1,blend(.79,.92,(j-8)/7)
   return [(1,1),(.89,1),(.76,1),(.64,1),(.5,1)][j-16]
  return dx,dy
 if k=='e':
  if j<=18:
   return [(.49,1),(.24,1),(0,1),(0,.93),(0,.8),(0,.71),(0,.52),
          (0,.35),(0,.21),(0,.09),(0,0),(.21,0),(.51,0),
          (.81,0),(1,0),(1,.15),(1,.26),(1,.37),(1,.45)][j]
  if j<43:
   # The open end of the bar and the counter collapse together at the right side.
   return (1,.45+.085*(j-18)/25)
  return [(1,.7),(1,.86),(1,1),(.77,1),(.49,1)][j-43]
 raise KeyError(k)
@lru_cache(maxsize=32)
def transit_form(k):
 bb,b,ops=operations(k)
 a=tuple(rectform(k,j,xy,bb) for j,xy in enumerate(b))
 return a,b,ops
def carved(k,x,y,w,h,t,tx=960,ty=540):
 if t>=1:return shifted(headline().piece(k,1 if k=='t' else 0).path,tx,ty)
 if t<=0:return box(x-w/2,y-h/2,x+w/2,y+h/2)
 start,end,ops=transit_form(k)
 q=sk.Path()
 j=0
 for n in ops:
  if n==0:q.close();continue
  vals=[]
  for j0 in range(j,j+abs(n)):
   a,b=start[j0]
   u,v=end[j0]
   xx=blend(x+(a-.5)*w,tx+u,t)
   yy=blend(y+(b-.5)*h,ty+v,t)
   vals+=[xx,yy]
  j+=abs(n)
  if n<0:q.moveTo(*vals)
  if n==1:q.lineTo(*vals)
  if n==2:q.quadTo(*vals)
  if n==3:q.cubicTo(*vals)
 return q
def alphabet(c,f):
 canvas(c,DUSK)
 t=f/100
 with local(c,960,540,3,orig=(810,540)):
  for k,key in enumerate('white'):
   p=carved(key,807+(k-2)*88,540,34,144,t)
   colorpath(c,p,BLANC)

def rolling(f):
 r=move(f,1291,1329,1.9)
 x=blend(X0,960,move(f,1297,1329,1.36))
 y=blend(500,540,move(f,1297,1329))
 d=30.875+1263*r
 return x,y,d
def blade_size(f,k):
 u=move(f,1294+k*.8,1326+k*.85,1.67)
 w=blend(4.446,34,u)
 h=blend(66,144,u)+90*hump(f,1301+(4-k),1324+(4-k))
 pitch=blend(9.2625,86,u)
 return (k-2)*pitch,w,h
def grooved(c,f):
 x0,y0,r=rolling(f)
 z=move(f,1280,1325,1.8)
 q=1-move(f,1283,1305,1.38)
 d0=(1-1.6*move(f,1182,1308,1.3))*q
 v=glide(BERRY,DUSK,z)
 disk(c,x0,y0,r,v)
 with clip(c,sk.Path().addCircle(x0,y0,r-.61)):
  for k,key in enumerate('white'):
   t=move(f,1324+1.5*k,1347+1.21*k,1.46)
   dx,w,h=blade_size(f,k)
   lum=move(f,1280+3*k,1301+1.7*k,1.4)
   target=960+153*(1-move(f,1327,1356))
   if t==0:
    with local(c,x0,y0,1,-9*d0):
     with local(c,dx,0,1,25*d0):
      block(c,-w/2,-h/2,w/2,h/2,change(PINK,BLANC,lum))
   else:colorpath(c,carved(key,x0+dx,y0,w,h,t,target),BLANC)
  u=s(f,1304,1280)
  if u>0:disk(c,x0,y0,12.35*u,change(PINK,BLANC,z))
def slip_words(c,f):
 g=headline()
 u=move(f,1327,1356);tx=960+153*(1-u)
 w,te=tuple(g.piece(key) for key in ('Want','lettering?'))
 x0,y0,_=rolling(f)
 dx,w0,h=blade_size(f,0)
 edge_left=bounds(carved('w',x0+dx,y0,w0,h,move(f,1324,1347,1.46),tx))[0]
 dx,w0,h=blade_size(f,4)
 edge=bounds(carved('e',x0+dx,y0,w0,h,move(f,1330,1351.84,1.46),tx))[2]
 w0,gap=g.piece('white').ink[0],g.piece('lettering?').ink[0]-g.piece('white').ink[2]
 r=max(tx+g.piece('white').ink[2],edge)+gap
 first=openup(f,1328,1343,1.78)
 second=openup(f,1334,1355,1.95)
 if first>0:
  # With its right edge registered to the first engraving, the first word
  # rises out of its baseline in one piece as the far side opens horizontally.
  lmax=edge_left-w0+w.ink[2]
  with clip(c,(lmax-473,392,lmax+8,540+w.ink[3]+3)):
   with local(c,edge_left-w0,540+132*(1-first)):colorpath(c,w.path,LIGHT,blur=(1-first)*7)
 if second>0:
  with clip(c,(r-9,392,r+724*second,698)):
   with local(c,r-te.ink[0]+53*(1-second),540):colorpath(c,te.path,LIGHT,blur=(1-second)*6)
def question(c,f):
 g=headline()
 if f<1336:room(c,f)
 else:canvas(c,DUSK)
 if f<1355:
  ytop=304-612*move(f,1318,1340)
  with clip(c,(0,ytop,1920,1081)):grooved(c,f)
  slip_words(c,f)
 else:
  flat(c,g.piece('white').path,BLANC,960,540)
  flat(c,g.piece('Want').path,LIGHT,960,540)
  flat(c,g.piece('lettering?').path,LIGHT,960,540)
def incision(c,f):
 if f<1280:press(c,f)
 else:question(c,f)

