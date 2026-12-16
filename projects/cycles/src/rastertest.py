"""Independent, nonconsecutive poster studies. This script never opens a video encoder."""
from render import guard,proj,Rasters,SLOTS,_draw
from PIL import Image,ImageDraw,ImageFont
import json,time,sys
import cv2,numpy as np
cv2.setNumThreads(1)
POSTERS=(4,64,140,246,442,558,732,817,1045,1180,1388,1580,1694,1842,1936,2079,2255,2321,2445,2616)
CHECKS=(20,90,189,315,344,469,492,539,648,687,757,881,1044,1084,1169,1417,1549,1662,1884,2108,2222,2273,2372,2529)
def grid(frames,name,width=1920,cell=416,cols=4):
 guard.budget(proj,10)
 thumb=round(cell*9/16)
 board=Image.new('RGB',(cols*(cell+6)+6,((len(frames)+cols-1)//cols)*(thumb+29)+6),(40,42,50))
 draw=ImageDraw.Draw(board)
 font=ImageFont.truetype(str(proj/'assets'/'Inter.ttf'),13)
 costs=[]
 with Rasters(width) as pool:
  for i0 in range(0,len(frames),SLOTS):
   guard.budget(proj,10)
   group=frames[i0:i0+SLOTS]
   first=time.perf_counter()
   pending=[pool.workers.submit(_draw,f,k) for k,f in enumerate(group)]
   for j,item in enumerate(pending):
    f,slot=item.result()
    assert f==group[j] and slot==j
    with pool.mem.buf[slot*pool.bytes:(slot+1)*pool.bytes] as data:
     a=np.frombuffer(data,'u1').reshape(width*9//16,width,4)
     tile=cv2.cvtColor(cv2.resize(a,(cell,thumb),interpolation=cv2.INTER_AREA),cv2.COLOR_BGRA2RGB)
     if f>=2586:
      ys,xs=np.where(a[:,:,1]>100)
      print('signature edges',xs.min(),xs.max(),ys.min(),ys.max(),'visual center',(xs.min()+xs.max()+1)*.5,(ys.min()+ys.max()+1)*.5,flush=True)
     del a
    x=6+((i0+j)%cols)*(cell+6);y=6+((i0+j)//cols)*(thumb+29)
    board.paste(Image.fromarray(tile),(x,y))
    draw.text((x+4,y+thumb+3),f'{f:04d}      {f/60.:.2f}s',font=font,fill='#DCE1FF')
   costs.append(round(time.perf_counter()-first,3))
 path=proj/'proof'/(name+'.png')
 board.save(path)
 print(name,costs,flush=True)
if __name__=='__main__':
 group=sys.argv[1]
 if group=='art':grid(POSTERS,'art-native',1920,416)
 elif group=='check':grid(CHECKS,'check-native',1920,416)
 else:raise ValueError(group)
