from trymark2 import *
def cap(c,t,x,y,z=64,k=DEEP):
 center(c,t,x,y,z,k,exact=True,f='plusjakartasans',wt=515,ls=-.035)
def pin(c,x,y,v):
 line(c,x,y-v,x,y+v,4,COOL)
 for j in [-1,1]:
  dot(c,x,y+v*j,14,WHITE)
  dot(c,x,y+v*j,14,COOL,1,6)
def rubber(c,x,y,r,k=SIENNA):
 with move(c,x,y,r/100,-23):
  p=ball(0,0,100)
  shape(c,p,k)
  with mask(c,p):
   ellipse(c,-130,-48,102,137,MILK,1,8)
   ellipse(c,131,48,102,137,MILK,1,8)
def letter(c,k):
 i=[0,5,9][k]
 with move(c,-6,0):
  place(c,glyph(i),792,540,95,[COOL,SIENNA,SIENNA][k])
  label(c,'wefto',878,540,107,DEEP,f='plusjakartasans',wt=510,ls=-.035,exact=True)
def board(c,r,k):
 bg=(0xfff6e8,CANVAS,0xeeeef1)[r]
 if r==2 and k==0:bg=LILAC
 rr(c,0,0,W,H,0,bg)
 if k==2:return letter(c,r)
 if r==0:
  if k==0:
   render(c,213,732,1490,1.05,Pose(tongue=.7,head=-6,swing=.6,pitch=-6))
   pin(c,390,538,251);pin(c,1460,538,251)
   cap(c,'The long and short of it.',964,210)
  else:
   x=957
   render(c,256,734,1420,.91,Pose(gaze=-.4,surprise=.74,tongue=.1))
   pin(c,544,560,218);pin(c,1342,560,218)
   for j in range(7):
    line(c,601+j*113,342,673+j*113,342,4,COOL)
   cap(c,'Pin',380,240,54,COOL);cap(c,'Repeat',939,240,63,COOL);cap(c,'Pin',1519,240,54,COOL)
   rr(c,683,850,554,116,32,DEEP)
   for x in [821,1080]:
    cap(c,'Repeat' if x==821 else '48 px',x,908,43,CANVAS)
   line(c,953,872,953,944,2,WHITE,.6)
 if r==1:
  if k==0:
   render(c,365,716,760,1.13,Pose(tongue=.43,pitch=2,gaze=.8,gaze_y=.3,surprise=.3,ear=.4))
   cap(c,'Go fetch',1345,529,77)
   rubber(c,1532,549,30,COOL)
  else:
   # Words open around the jumper
   cap(c,'Sunday',317,525,73)
   cap(c,'Fetch',1543,525,73)
   line(c,130,662,501,662,4,DEEP)
   line(c,1365,662,1751,662,4,DEEP)
   with move(c,954,577,1,-9):
    render(c,-402,51,830,1.14,Pose(run=.85,phase=.18,ear=.91,swing=.7,tongue=.54,pitch=-9,scarf=1),False)
   ellipse(c,963,792,330,17,0x603e1f,.11)
   rubber(c,1417,216,54,COOL)
   cap(c,'North Park    ·    10 am',951,939,49)
 if r==2:
  if k==0:
   q=Pose(ear=.14,swing=-.45,tongue=.92,pitch=-14,gaze=.94,gaze_y=-.78,wag=.52,surprise=.63)
   with move(c,768,840,4,-33):
    shape(c,[(-49,-39),(39,7),(27,123),(-90,131)],PITCH)
    shape(c,[(-91,71),(16,114),(14,139),(-90,105)],SIENNA)
    face(c,q)
   rubber(c,1406,204,117,SIENNA)
  else:
   for j,(x,y,w,h,ang,bk,col) in enumerate([(130,237,561,605,-4,CANVAS,2),(750,100,485,801,8,MINT,1),(1290,318,549,426,-6,LILAC,2)]):
    with move(c,x+w/2,y+h/2,1,ang):
     rr(c,-w/2,-h/2,w,h,9,bk)
     cap(c,'Sunday Fetch',0,-h*.296,min(46,w*.102))
     render(c,-w*.423,h*.175,w*.85,.6,Pose(run=.55,phase=.25*j,ear=.78,tongue=.44,pitch=-15+6*j,clothes=col))
     cap(c,'North Park    ·    10 am',0,h*.357,24)
   rubber(c,716,128,64,SIENNA);rubber(c,1257,824,54,COOL)
if __name__=='__main__':
 s,c=dest(1936,1096,WHITE)
 for i in range(9):
  r,k=divmod(i,3)
  with move(c,k*644+4,r*364+4,1/3):
   with cropped(c,0,0,W,H):
    board(c,r,k)
 write_snapshot(s,D/'proof/route-options.png')
