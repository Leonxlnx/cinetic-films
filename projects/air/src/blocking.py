"""Evaluate motion and button coordinates in final pixels before rendering."""
from common import *
import open_air as initial
import gallery_motion as gallery
import trim as edit
import cut_motion as cut
import deck
from hardware import lcd
def intervals():
 return [(242,299),(303,345),(345,359),(375,393),(406,414),(414,436),
   (522,550),(550,571),(571,608),(608,720),(720,773),(773,807),(807,838),
   (838,930),(968,1013),(1013,1053),(1053,1126),(1126,1137),(1137,1178),
   (1200,1230),(1230,1262),(1262,1294),(1294,1355),(1355,1410),(1410,1467),(1467,1498),
   (1529,1558),(1558,1598),(1598,1672),(1672,1716),(1716,1777),(1777,1800)]
def cursor(f):
 if f<299:
  a=flow(f,241.,282.,1.77)
  return initial.search_view(f).project(1348.-728.*a,734.-272.*a-42.*sin(a*pi))
 if f<436:return gallery.gallery_view(f).project(*gallery.gallery_motion(f)[:2])
 if f<908:return edit.framing(f).project(*edit.trim_cursor(f)[:2])
 if f<930:return cut.transfer_view(f).project(*cut.transfer(f)[:2])
 s=cut.drive(f)
 x,y,_=s.pointer
 if 1053<=f<1126:return cut.front_stage(f).project(lcd(101.2,x/1470.,y/955.5))[0]
 return cut.shot(f,s).project(x,y)
def travel(f,pose,secondary=False):
 p=pose(f)
 x,z=deck.layout[p.other if secondary else p.key]
 a=p.project((x,.02,z),(x,.02-(p.depth if secondary else p.press),z))
 return dict(key=p.other if secondary else p.key,frame=f,pressed=a[1].round(1).tolist(),travel=round(float(np.linalg.norm(a[1]-a[0])),2))
def pathcheck(verbose=True):
 out=[];frames={}
 for a,b in intervals():
  xy=np.array([cursor(f) for f in range(a,b)])
  for i,q in enumerate(xy):frames[a+i]=q
  x,y=xy.T
  good=(x>=0)&(x<=1920)&(y>=0)&(y<=1080)
  speed=np.linalg.norm(np.diff(xy,axis=0),axis=1)*good[1:]*good[:-1]
  pos=int(speed.argmax())
  row=dict(start=a,end=b,fastest=a+pos,pixels=round(float(speed[pos]),1),visible=round(float(good.mean()),3))
  if verbose:print(a,b,'visible',row['visible'],'max visible',row['pixels'],'at',a+pos)
  out.append(row)
 contacts=[]
 for f in [281,291,356,383,411,562,600,654,712,769,824,908,1034,1110,1137,1175,1256,1321,1387,1442,1485,1575,1650,1730,1796]:
  xy=frames[f]
  ok=0.<xy[0]<1920. and 0.<xy[1]<1080.
  contacts.append(dict(frame=f,xy=xy.round(1).tolist(),visible=bool(ok)))
  if verbose:print(f,xy.round().astype(int),'visible' if ok else 'CROPPED')
 keys=[travel(149,initial.key_pose),travel(451,gallery.space),travel(939,cut.switch_pose),travel(961,cut.switch_pose,True),travel(1199,cut.chord_pose),
    travel(1510,cut.chord_pose),travel(1527,cut.chord_pose,True)]
 if verbose:
  for row in keys:print(row)
 receipt=dict(intervals=out,contacts=contacts,keys=keys)
 (proof/'blocking.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
 return receipt
if __name__=='__main__':pathcheck()
