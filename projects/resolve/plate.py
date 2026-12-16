"""Critical print checks, each made independently. No video or sequence writes."""
from studio import *
from render import Page,write_json
import audio_study
import verify
import finish
import mix
def closing():
 anchor=(960,540)
 ids=[2419,2545,2561,2577,2592]
 plate=np.zeros((552,1230,3),np.uint8)
 for v in (0,1):
  page=Page(1920,v)
  for i,f in enumerate(ids):
   guard.budget(R,10)
   shot=page(f)
   ctr=[int(round(x)) for x in (finish.settle_point(f,v) if i<2 else anchor)]
   x=ctr[0]-122;y=ctr[1]-126
   u=1+i*246;t=1+v*276
   tile=shot[y:y+252,x:x+244,:3]
   plate[t:t+252,u:u+244]=tile
   cv.putText(plate,str(f),(u+6,t+269),cv.FONT_HERSHEY_DUPLEX,.49,(240,240,240),1,cv.LINE_AA)
   if f>=2592:
    print('Mark',v,verify.native_bounds(shot[:,:,:3]))
    assert np.array_equal(shot,page(2699))
 print(store('letters-release.jpg',plate,99))
def relation():
 page=Page(960)
 plate=np.zeros((620,1600,3),np.uint8)
 for i,f in enumerate([862,959,1095,1118,1274,1313,1714,1891,2066]):
  guard.budget(R,10)
  shot=page(f)
  if i<2:
   ctr=(517,242) if i==0 else (650,251)
   x=ctr[0]-200;y=ctr[1]-97
   tile=shot[y:y+194,x:x+400,:3]
   u=i*400;t=0
  elif i<4:
   tile=shot[264:458,280:680,:3]
   u=i*400;t=0
  elif i<6:
   tile=shot[40:421,280:680,:3]
   u=(i-4)*400;t=208
  else:
   if i==6:
    tile=shot[50:431,280:680,:3]
    u=800;t=208
   elif i==7:
    tile=shot[199:431,540:940,:3]
    u=1200;t=208
   else:
    tile=shot[35:181,540:940,:3]
    u=1200;t=443
  plate[t:t+tile.shape[0],u:u+tile.shape[1]]=tile
  cv.putText(plate,str(f),(u+6,t+23),cv.FONT_HERSHEY_DUPLEX,.53,(120,150,178),1,cv.LINE_AA)
 print(store('material-check.jpg',plate,99))
def taps():
 for j,rate,cut in [(0,.842,'clink1_0'),(1,.919,'clink2')]:
  take=mix.tap(j,rate,801)
  clack=mix.impact(cut,[.95,1.21][j],9200,800,.1)
  for name,z in [('spark',take),('clack',clack)]:
   v=mix.mono(z)
   env=np.max(np.abs(v[:len(v)//240*240].reshape((-1,240))),axis=1)
   print(name,j,'5ms rel',np.round([mix.db(x/env.max()) for x in env[:15]],1))
if __name__=='__main__':
 closing()
 relation()
 taps()
 audio_study.impression()


