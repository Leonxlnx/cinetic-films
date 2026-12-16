"""Carry measured distances from the dated rows into the active request.

These marks use the very same record order and height ratios as the large
figure. The second treatment condenses the five visible rows first.
"""
from paper import *

FIVES=2
START=384.
HOT=0xd35d35
COOL=0x465f64
EDGE=0x8c928b
@memo(1)
def measures():
 return [float(h) for i,a,b,h in episodes()]
def request(t,file,period):
 x,y=period[:2]
 return arc(step(t,486,537,soft),file,(x+39.,384.),(x,y))
def tip(f,route):
 five=route==FIVES
 s=step(f,START,408,soft)
 start=(1278.,531.)
 stop=(852.,389.) if five else (604.,434.)
 ctrl=(990.,387.) if five else (1051.,374.)
 return arc(s,start,ctrl,stop)
def anchor(f,file,route):
 if f<=408:return tip(f,route)
 ref=tip(408,route)
 if route==FIVES:return arc(step(f,408,438,soft),ref,(1047.,408.),file)
 # Pass below the plot and above the rising filename. Reserve a short,
 # vertical drop over the true baseline of the full stop after the year.
 x=lerp(ref[0],file[0],step(f,410,433,soft))
 y=lerp(ref[1],473.,step(f,408,416,soft))
 y+= (file[1]-473.)*step(f,429,438,soft)
 return x,y
def press_state(f,route):
 # At first the top of the selected column is the copper point beside 41 m.
 five=route==FIVES
 x,y=tip(f,route)
 e=step(f,START,408,soft)
 pitch=lerp(0,108. if five else 21.60,e)
 scale=lerp(42.5/41.,1.61 if five else .542,e)
 zero=y+41.*scale
 return x-pitch,zero,pitch,scale
def bar(c,x,y,width,h,col,alpha,shine=0):
 if h<.4 or width<.25 or alpha<=.005:return
 radius=min(1.,.12*width,h*.319)
 box(c,x-width*.5,y-h,width,h,col,radius,alpha)
 if width>6 and h>8:
  line(c,x+.26*width,y-h+1,x+.26*width,y-2,0xf6ebd9,min(1.63,width*.145),alpha*.37)
 if shine>.01:
  line(c,x-width*.37,y-h,x+width*.37,y-h,0xe37548,1.15,alpha*shine)
def fold_rules(c,f,route):
 # The six real ledger rules retain their positions until each respective
 # reading is released. The fifth row retracts last.
 x0,zero,gap,scale=press_state(f,route)
 for i in range(-1,5):
  start=380+abs(i-1)*2.65
  if i<0:start=378
  shrink=step(f,start,start+20,soft)
  if shrink>=1:continue
  x=x0+max(0,i)*gap
  y=lerp(488.5+85*i,zero,shrink)
  left=lerp(477,x,shrink);right=lerp(1443,x,shrink)
  col=0xb3aea0 if i>=0 else 0xcac6b9
  line(c,left,y,right,y,col,1.52,.92*(1-shrink**6))
def draw(c,f,file,period,route=1):
 if f<=363 or f>=520:return
 data=measures()
 if f>=377 and f<=413:fold_rules(c,f,route)
 five=route==FIVES
 x0,zero,pitch,scale=press_state(f,route)
 # Gather the measured heights into an index above the file. The index is
 # drawn from the data itself and travels back into the moving punctuation.
 packed=step(f,414,450,soft)
 arrive=step(f,475,512,soft)
 rx,ry=request(f,file,period)
 target=arc(arrive,(960.,443.),(977.,306.),(rx,ry))
 count=5 if five else 36
 chip_gap=33. if five else 7.57
 for j,h in enumerate(data):
  if five and j>=count:continue
  lead=abs(j-1)
  active=step(f,384.+.324*lead,401.+.324*lead,out)
  lift=step(f,384.+.324*lead,404.+.324*lead,out)
  if j==1:
   active=step(f,365,381,soft)
   lift=step(f,366,383,soft)
  if not active:continue
  # The extracted strip contracts toward the two-word request before the
  # punctuation arrives. Keep the question's full reading time untouched.
  delay=unit(lead/(count-1.))
  shrink=step(f,414+delay*3.1,444+delay*3.1)
  close=step(f,473+delay*6.,511+delay*5.,soft)
  chip_scale=.765 if five else .183
  chip_width=11.1 if five else 4.54
  x=lerp(x0+j*pitch,target[0]+(j-.5*(count-1))*chip_gap*(1-close),shrink)
  if five and j!=1:x+=12*math.sin(math.pi*lift)
  y=lerp(zero,target[1],shrink)
  k=lerp(scale,chip_scale*(1.-close),shrink)
  width=lerp(29. if five else 12.74,chip_width,shrink)
  width*=lerp(.42,1.,lift)*(1.-close**2)
  if j==1:width*=lerp(.34,1.,step(f,381,401,soft))
  colour=lerpk(0xc67652,COOL,step(f,390+delay*9,410+delay*9,soft))
  if j==1:colour=HOT
  shade=lerpk(colour,HOT,close*close)
  intensity=active*(1.-close**5)
  hot=step(f,393+delay*9,402+delay*9)-step(f,409+delay*9,426+delay*9)
  bar(c,x,y,width,k*h*lift,shade,intensity,hot)
 if f<=506:
  rise=step(f,381,409,soft)
  xs=lerp(x0+.05*pitch,target[0]-(count-1)*.5*chip_gap*(1.-arrive),packed)
  xe=lerp(x0+(count-1)*pitch,target[0]+(count-1)*.5*chip_gap*(1.-arrive),packed)
  b=lerp(zero,target[1],packed)
  if xe>xs:line(c,xs,b,xe,b,EDGE,1.26,.78*rise*(1-arrive))


