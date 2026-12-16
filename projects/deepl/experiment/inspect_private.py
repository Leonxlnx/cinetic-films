"""Record the two readings of the same selected address at phone scale."""
from leaf import *
import cv2 as cv
import json
cv.setNumThreads(1)
def sampled(path,points,source=0):
 cap=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,1])
 if not cap.isOpened():raise RuntimeError('No FFmpeg decoder in this OpenCV build.')
 need=set(points)
 begin=min(need)
 if begin>source:cap.set(cv.CAP_PROP_POS_FRAMES,begin-source)
 out={}
 for f in range(begin,max(need)+1):
  if not cap.grab():raise RuntimeError('Missing '+str(f))
  if f in need:
   ok,pix=cap.retrieve()
   if not ok:raise RuntimeError('Decode failed at '+str(f))
   out[f]=pix
 cap.release()
 return out
def contact(name,sources,ordered,cols,width=384):
 top=6
 pad=7
 fh=round(width*9/16)
 pitch=20
 cw=cols*(width+pad)+pad
 ch=math.ceil(len(ordered)/cols)*(fh+pitch+pad)+pad+top
 s=sk.Surface(cw,ch)
 c=s.getCanvas();c.clear(0xffe6eef4)
 for j,(k,f) in enumerate(ordered):
  x=pad+j%cols*(width+pad);y=top+pad+j//cols*(fh+pitch+pad)
  data=sources[k][f]
  tile=cv.resize(data,(width,fh),interpolation=cv.INTER_AREA)
  rgba=cv.cvtColor(tile,cv.COLOR_BGR2RGBA)
  im=sk.Image.fromarray(rgba,colorType=sk.ColorType.kRGBA_8888_ColorType)
  c.drawImage(im,x,y)
  U(k+'   '+str(f),12,x+1,y+fh+pitch*.5,500,align=0).draw(c,NAVY)
 save(s,HERE/(name+'.png'))
def inspect(name):
 meta=json.loads((HERE/(name+'.json')).read_text())
 span=[784,814,833,849,861,868,872,874,876,878,880,884,890,910,920,933,943,948,954,961,966,974,984,1045]
 compare=[850,870,875,879,884,922,939,951,958,973]
 need=sorted(set(span+compare))
 guard.budget(HERE,10)
 src=sampled(HERE/(name+'.mp4'),need,meta['start'])
 old=sampled(ROOT/'final.mp4',compare)
 sources={'A':old,'B':src}
 contact(name+'-turning',sources,[('B',f) for f in span],4,392)
 pairs=[]
 for a,b in zip(compare[::2],compare[1::2]):
  pairs.extend([('A',a),('B',a),('A',b),('B',b)])
 contact(name+'-compare',sources,pairs,4,392)
 for f in (874,879,884,922,939,951,958,973):
  cv.imwrite(str(HERE/(name+'-'+str(f)+'.png')),src[f])
 print(name,'A/B comparison from decoded frames',flush=True)
if __name__=='__main__':inspect(sys.argv[1])

