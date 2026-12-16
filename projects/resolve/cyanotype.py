"""Alternate photographic contact proof for the precise structural handoff.

The film positive and this blueprint use identical projected members. Their ink
values change at a score cut. A moving elevation rule releases the next proof.
"""
from paper import *
from math import floor
from ignition import ramp
from functools import lru_cache as memo

HIT=1714
RELEASE=1828
END=1917
@memo(1)
def cold():
 return ramp((0,35,56,85,124,170,213,248,255),
 (0xfff8e6,0xffefd1,0xf6deb7,0xf6c999,0xc0ad8e,0x768384,0x374b56,0x122431,0x0d1d2b))
def negative(raw):
 b,g,r,a=cv.split(raw)
 y=cv.cvtColor(raw,cv.COLOR_BGRA2GRAY)
 out=cv.applyColorMap(y,cold())
 # A warm deposition remains orange even when the iron becomes a white print.
 spread=cv.subtract(r,b)
 mask=cv.multiply(cv.subtract(spread,23),2.56)
 o1,o2,o3=cv.split(out)
 o3=cv.add(o3,mask)
 o2=cv.addWeighted(o2,1.,mask,-.08,0.)
 o1=cv.addWeighted(o1,1.,mask,-.26,0.)
 return cv.merge([o1,o2,o3,a])
def bar(img,top,bottom,k):
 h,w=img.shape[:2]
 a=max(0,min(h,int(top)));b=max(0,min(h,int(bottom)))
 if b>a:img[a:b,:,0:3]=[k&255,(k>>8)&255,k>>16]
def press(img,f,style=1):
 if not style or f<HIT or f>=END:return img
 h,w=img.shape[:2]
 if f<RELEASE:
  img[:]=negative(img);return img
 p=step(f,RELEASE,END,soft)
 if style==2:
  # Narrow remnant in the direction in which the new ground is drawn.
  x=round(p*w)
  if x<w:img[:,x:]=negative(img[:,x:])
  border=max(1,int(round(4*w/1920)))
  if x<w:
   img[:,x:x+border,0:3]=[65,109,215]
  return img
 # The upper and lower witness lines split from one level. The public and
 # local version use the same positions and neighboring inks.
 import finish
 start=(finish.compare_state(RELEASE)[1]/1080.)*h
 far=lerp(start,-2,step(f,RELEASE,RELEASE+27))
 y2=lerp(start,h+2,p)
 y1=max(0,min(h,int(round(far))))
 y2=max(0,min(h,int(round(y2))))
 if y1:img[:y1]=negative(img[:y1])
 if y2<h:img[y2:]=negative(img[y2:])
 # A single stroke goes through the print bed. Allow motion exposure at its edge.
 r=max(.8,2.4*h/1080)
 if 1<y1<h-2:bar(img,y1-r,y1,0xbd5f3d)
 if 1<y2<h-2:bar(img,y2,y2+r,0xe68853)
 return img

def board():
 import finish
 frames=[1687,1713,1715,1727,1752,1808,1839,1858,1872,1881,1899,1923]
 a=416;b=a*9//16
 s,c,im=canvas(a,b)
 out=np.zeros(((b+14)*4,a*3,3),np.uint8)
 for i,f in enumerate(frames):
  if i%3==0:guard.budget(R,10)
  c.save();finish.paint(c,f,a);c.restore()
  press(im,f)
  y=i//3*(b+14);x=i%3*a
  out[y:y+b,x:x+a]=im[:,:,:3]
  cv.putText(out,str(f),(x+3,y+b+11),cv.FONT_HERSHEY_DUPLEX,.39,(235,235,235),1,cv.LINE_AA)
 print(store('coldprint.jpg',out,97))
 s,c,im=canvas()
 for f,key in ((905,'clast-b'),(1793,'elevation-b'),(1577,'noun-b')):
  c.save();finish.paint(c,f,1920);c.restore()
  press(im,f)
  roi=im[153:659,929:1495,:] if f==905 else cv.resize(im,(960,540),interpolation=cv.INTER_AREA)
  print(store(key+'.jpg',roi,99))

if __name__=='__main__':board()


