"""Independent still studies of shutter duration and print size."""
from expose import *
from dataclasses import dataclass
@dataclass
class Pose:
 f:int
 x:int
 y:int
 w:int=422
 h:int=190
 def piece(self,p):
  return p[self.y-self.h//2:self.y+self.h//2,self.x-self.w//2:self.x+self.w//2]
def plate(patches,name,cols):
 last=patches[-1]; h,w=last[0].shape[:2]
 n=math.ceil(len(patches)/cols)
 Wp=(w+6)*cols+6;Hp=(h+26)*n+6
 image=sk.Surface(Wp,Hp)
 c=image.getCanvas();c.clear(0xffc7dae7)
 out=np.zeros((Hp,Wp,4),np.uint8)
 for i,(piece,label) in enumerate(patches):
  x=6+(i%cols)*(w+6);y=6+(i//cols)*(h+26)
  obj=sk.Image.fromarray(piece.copy(),colorType=sk.ColorType.kBGRA_8888_ColorType)
  c.drawImage(obj,x,y)
  U(label,12,x+1,y+h+10,500,align=0).draw(c,NAVY)
 save(image,'review/'+name+'.png')
def shutter_tests():
 optical=Exposure()
 tests=[Pose(43,1144,540),Pose(127,820,545),Pose(225,1264,541),
        Pose(1389,939,666),Pose(1749,1131,477),Pose(2239,1180,538),Pose(2484,632,540)]
 for page in [0,1]:
  images=[]
  for p in (tests[:3] if page==0 else tests[3:]):
   f=p.f
   v,t,b=optical.motion[f]
   for width in (.62,1.,1.4):
    n,a=exposure(v,W,width)
    start=time.monotonic()
    q=optical.draw(f,(n,a,t,b))
    elapsed=time.monotonic()-start
    print(f,width,n,'%.2f'%a,'%.3f s'%elapsed,flush=True)
    label='%4d   %3.0f°   %d points'%(f,a*360,n)
    images.append((p.piece(q).copy(),label))
  plate(images,'duration'+str(page),3)
def coverage_tests():
 screen=Exposure(960)
 # Check that all strokes, masks and shadows stay inside their accounting strip.
 times=[]
 for f in (22,124,224,347,552,735,818,979,1201,1448,1691,1786,1991,2233,2538):
  start=time.monotonic()
  q=screen.draw(f).copy()
  times.append(time.monotonic()-start)
  a=screen.draw(f,uncropped=True)
  d=cv.absdiff(a,q)
  print(f,screen.n,round(times[-1],4),'outside error',d.max(),int(np.sum(d>1)),flush=True)
 print('median %.4f s  mean %.4f s'%(np.median(times),np.mean(times)))
def displays():
 large=Exposure()
 phone=Exposure(960)
 images=[]
 for f in (86,285,482,681,780,1724,1897,2339):
  for viewer in (phone,large):
   img=viewer.draw(f).copy()
   tiny=cv.resize(img,(384,216),interpolation=cv.INTER_AREA)
   images.append((tiny,'%d  via %d'%(f,viewer.width)))
 plate(images,'mobile-comparison',4)
if __name__=='__main__':
 tests={'shutter':shutter_tests,'coverage':coverage_tests,'mobile':displays}
 for cmd in sys.argv[1:]:
  guard.budget(ROOT,10);tests[cmd]()
