"""The contact between a line of type and the moving print surface.

For each shaped letter, measure when the lowest ink crosses the bank. The
displaced surface travels in both directions. The sum is bounded so that
where the letters touch, there is still a single continuous edge to the page.
Everything decays before the next word reaches its printing position.
"""
from stock import *
from headlines import phrase

MODE='both'
LINE='wrap'
FIRST=1076
LAST=1110
CELLS=480
STEPS=np.linspace(0.,W,CELLS+1)

def active(t):
 return FIRST<t<LAST and MODE in ('wake','both')

def first_contact(g):
 for gl in phrase(LINE).clusters:
  if gl.path.isEmpty():continue
  p=gl.left+.5*gl.advance
  x,y,theta=g.locate(p+g.clearance(LINE,gl.start))
  a,top,r,bottom=gl.ink
  onset=1073+p*.0065
  rest=slip(onset,(1000,117),(1039,162),(1084,171),(1116,191),(1159,173))
  travel=rest-(bottom-CY)*cos(theta*pi/180)
  strike=onset+13*(clip(travel/310)*.6)**.5
  yield x,strike,min(44,max((r-a)*.49,23)),min(1.09,.55+(r-a)*.006)

def disturb(g,coordinates):
 t=g.t
 q=np.zeros_like(coordinates)
 for x,strike,spread,strength in first_contact(g):
  age=t-strike
  if age<-4 or age>19:continue
  dx=coordinates-x
  # The word depresses the stock, then a smaller return travels outward.
  contact=gauss(age,2.1,1.83)
  return_ink=gauss(age,6.1,2.33)
  swell=gauss(age,9.75,2.8)
  a=np.exp(-.5*(dx/spread)**2)
  b=np.exp(-.5*((dx-10*age)/spread)**2)+np.exp(-.5*((dx+10*age)/spread)**2)
  support=fade(age,-4,-1.72)*(1-fade(age,13,19))
  q+=support*strength*((contact-.41*return_ink)*a+(.16*swell-.20*return_ink)*b)
 grain=39 if MODE=='wake' else 24
 pressure=grain*np.tanh(q*1.16)
 return pressure*fade(t,FIRST,FIRST+3)*(1-fade(t,LAST-8,LAST))

def bend(g,y):
 # During contact the page is horizontal. The original source has merely
 # exchanged its two axes. Fixed coordinate endpoints avoid an edge seam.
 v=g.k.mesh(H*(1-STEPS/W))
 yy=y+g.amplitude*(v-915.)+disturb(g,STEPS)
 ps=sk.Path()
 ps.moveTo(-2,yy[0]);ps.lineTo(0,yy[0])
 for x,q in zip(STEPS[1:],yy[1:]):ps.lineTo(x,q)
 ps.lineTo(W+2,yy[-1]);ps.lineTo(W+2,H+5);ps.lineTo(-2,H+5);ps.close()
 return ps
def wet_ink(t):
 return 1076<t<1098 and MODE in ('paper','both')
def reversal(x):
 return .985*fade(x,.12,.30)*(1-fade(x,.625,.955))

def boards():
 from cut import Sensor
 from readiness import paper
 global MODE
 keep=MODE
 width=432
 sensor=Sensor(width)
 # Show the material just around the edge at a useful proof size.
 frames=[1079,1082,1085,1088,1091,1095,1100]
 modes=['quiet','paper','wake','both']
 h=150
 img,put=paper(width,h,len(modes),len(frames))
 try:
  for i,t in enumerate(frames):
   bench.budget()
   for j,mode in enumerate(modes):
    MODE=mode
    im=sensor.rgb(t)
    put(im.crop((0,58,width,58+h)),i,j,t,mode)
 finally:MODE=keep
 img.save(bench.path('proof/contact.jpg'),quality=96,subsampling=0)
 print('Contact study',img.size,flush=True)

if __name__=='__main__':
 import os
 assert os.getenv('CINETIC_JOB_CAPPED')
 import impression as active_module
 active_module.boards()
