"""Comparative contact sheets for the two revisions to the scored preview."""
from studio import *
from render import Page,store
import sheet,tips,ironwork,render
def files():
 for sli,frames in enumerate(((376,388,393,400,409,417,428),(440,463,483,491,498,509,529))):
  plate=np.zeros((len(frames)*184,3*462,3),np.uint8)
  for variant in (0,1,2):
   page=Page(960)
   sheet.PULL=variant
   for j,f in enumerate(frames):
    guard.budget(R,10)
    shot=page(f)
    x=462*variant;y=184*j
    pic=shot[51:470,102:858,:3] if sli==0 else shot[143:354,175:785,:3]
    if sli==0:pic=shot[45:405,60:900,:3]
    tile=cv.resize(pic,(460,162 if sli else 182),interpolation=cv.INTER_AREA)
    h=tile.shape[0]
    plate[y:y+h,x:x+460]=tile
    cv.putText(plate,str(f),(x+8,y+18),cv.FONT_HERSHEY_DUPLEX,.46,(103,104,97),1,cv.LINE_AA)
  print(store('pull-%d.jpg'%sli,plate,99))
 sheet.PULL=1
def pins():
 guard.budget(R,10)
 print('Selected tip indices',tips.lead_indices())
 for j in (0,1):
  sel=np.arange(1661,1689)
  centers=np.asarray([tips.trajectory(f,j)[0].mean(axis=0) for f in sel])
  change=np.linalg.norm(np.diff(centers,axis=0),axis=1)
  print(j,centers[::6].round(1),change[::3].round(2))
 t=np.zeros((6*164,2*540,3),np.uint8)
 p=Page(1920)
 for i,f in enumerate((1618,1633,1643,1655,1661,1673)):
  for k,amount in enumerate((0.,1.)):
   guard.budget(R,10)
   tips.AMOUNT=amount
   shot=p(f)
   x=540*k;y=i*164
   t[y:y+162,x:x+538]=shot[464:626,691:1229,:3]
   cv.putText(t,str(f),(x+8,y+22),cv.FONT_HERSHEY_DUPLEX,.5,(100,100,100),1,cv.LINE_AA)
 print(store('two-edges.jpg',t,99))
def marks():
 for f in (364,411,432,456,497,513):
  page=Page(1920)
  shot=page(f)
  print(store('file-%d.jpg'%f,shot[110:820,316:1604],98))
if __name__=='__main__':
 files()
 pins()
 marks()

