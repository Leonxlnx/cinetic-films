"""Alternative constructions for the final separation.

Three independent travels open a balanced spread about the page center.
The actual layer contents occupy the same vertical measure. In particular,
the missing width between the colored and uncolored plate equals the shift
of the very same edge. These are editorial illustrations of source layers.
"""
from stock import *
from banks import active
from controls import handles
import journal,plate,water
import os,sys

MODE='paper'
BANK=active(1.)
TINT=0xffa7f175
def positions(a,b,q,mode):
 if mode=='offset':
  return (-189*a,18*a),(-62*a,0.),(119*b,-16*b),(122*q+119*b,-45*q-16*b)
 if mode=='study':
  return (-90*a,4*a),(5*a,1*a),(122*b,-7*b),(156*q+122*b,2*b)
 gaps={
  'paper':(102,79,148),'arc':(102,89,145),
  'clear':(92,106,82),'veil':(101,86,138),
  'split':(102,83,147),'peel':(102,82,148),'press':(94,77,162),
  'fade':(102,79,148)}
 i,j,k=gaps[mode]
 u,v,w=i*a,j*b,k*q
 edge=u+v+w
 stock=(-edge,0.)
 vector=(-edge+2*u,0.)
 image=(edge-2*w,0.)
 color=(edge,0.)
 if mode=='arc':image,color=color,image
 return stock,vector,image,color

def travel(t):
 paper=lead(t,2384,2429,.52)*(1-lead(t,2471,2509,.49))
 photo=lead(t,2397,2449,.45)*(1-lead(t,2461,2505,.54))
 dye=lead(t,2414,2450,.5)*(1-lead(t,2462,2491,.42))
 selected=lead(t,2394,2422,.57)*(1-lead(t,2469,2504,.44))
 return paper,photo,dye,selected

def front(q,dx,mode):
 if mode=='peel':phase=fade(q,.02,.83)
 elif mode=='press':phase=q**.62
 else:
  # Open promptly without stepping the first or the last paper edge.
  phase=slip(q,(0,0,2.4),(.18,.34,1.19),(.71,.82,.71),(1.,1.,.51))
 return BANK.scale_x(phase,W-dx)

def planes(c,a,b,q,h,mode):
 paper,vector,photo,dye=positions(a,b,q,mode)
 with at(c,*paper):
  with inside(c,BANK.clipping(False,0,H,0)):
   rect(c,0,0,W,H,MILK)
   journal.furniture(c)
   journal.body(c,BANK)
 with at(c,*vector):
  path(c,BANK.clipping(outer=W),TINT)
  if h>.01:handles(c,BANK,2,h,1.8,h)
 def paint_photo(reduction):
  with at(c,*photo):
   with inside(c,BANK.clipping(outer=W)):
    if reduction<=.005:plate.place(c,3)
    else:plate.place(c,3,0,reduction)
 def print_blue(sheet,ink):
  if max(sheet,ink)<.003:return
  with at(c,*dye):
   with inside(c,BANK.clipping(outer=W)):
    if sheet>0:rect(c,0,0,W,H,alpha(MILK,sheet))
    if ink>0:water.lift(c,plate.PHOTO_BOX,opacity=ink,grade=3)
 if mode in ('peel','press','paper'):
  # Opening the image and ink layers exposes a new region at the right.
  # That exposed edge travels back over the picture to pick up the ink.
  # No flat opacity ramp or double image is needed at the crossing.
  paint_photo(fade(q,.22,.77))
  if q>0:
   dx=dye[0]-photo[0]
   edge=front(q,dx,mode)
   with at(c,*dye):
    with inside(c,edge.clipping(outer=W)):
     rect(c,0,0,W,H,MILK)
     water.lift(c,plate.PHOTO_BOX,grade=3)
     if mode!='paper':water.lift(c,plate.PHOTO_BOX,grade=3,solid=0xff064ff6,opacity=.39)
  return
 if mode=='arc':
  print_blue(b,b)
  paint_photo(fade(q,.0,.78))
 elif mode=='fade':
  paint_photo(q)
  print_blue(fade(q,.01,.58),q)
 elif mode=='split':
  paint_photo(b)
  with inside(c,(0,0,W+photo[0],H)):
   print_blue(q,b)
 elif mode=='veil':
  paint_photo(b)
  print_blue(q*.56,b)
 else:
  paint_photo(b)
  with inside(c,(-280,photo[1],W+photo[0]+280,H)):
   print_blue(0,b)

def study():
 from cut import Sensor
 from readiness import paper
 from PIL import Image,ImageDraw,ImageFont
 global MODE
 keep=MODE
 modes=['offset','clear','veil','arc','paper','split']
 n=len(modes)
 w=512
 cam=Sensor(w)
 sheet=Image.new('RGB',(2*(w+2),3*(cam.height+22)),(30,32,31))
 pen=ImageDraw.Draw(sheet)
 font=ImageFont.truetype(str(bench.path('assets/inter.ttf')),14)
 try:
  for i,key in enumerate(modes):
   bench.budget()
   MODE=key
   x,y=(i%2)*(w+2),i//2*(cam.height+22)
   sheet.paste(cam.rgb(2451),(x,y))
   pen.text((x+7,y+cam.height+1),key,font=font,fill='#eeeeee')
 finally:MODE=keep
 sheet.save(bench.path('proof/closing.png'))
def compare(first='offset',second='paper',third='arc'):
 from cut import Sensor
 from readiness import paper
 global MODE
 keep=MODE
 modes=[first,second,third]
 frames=[2397,2414,2423,2436,2450,2484,2498] if first=='offset' else [2420,2426,2431,2435,2447,2476,2480]
 w=416
 cam=Sensor(w)
 h=cam.height
 sheet,put=paper(w,h,len(modes),len(frames))
 try:
  for j,mode in enumerate(modes):
   MODE=mode
   bench.budget()
   for i,f in enumerate(frames):
    put(cam.rgb(f),i,j,f,mode)
 finally:MODE=keep
 name='closing-travel' if first=='offset' else 'open-'+first
 sheet.save(bench.path('proof/'+name+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 import leaves as test
 if len(sys.argv)==1:test.study()
 test.compare(*sys.argv[1:])
