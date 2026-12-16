"""Fit the image layer and vector parent into real, square layer thumbnails.

Compare alternative crops and zoom levels with the matching moving plate.
Also check the source and result colors on the two sides of the HSL wheel.
No reference capture is placed on either surface.
"""
import bench as b
from cut import Sensor
from readiness import paper
from stock import *
import os,controls,retouch,plate

def chapters():
 keep=controls.PREVIEWS
 sheet,place=paper(490,212,2,6)
 try:
  for i,(f,x,y) in enumerate([(460,520,328),(494,520,328),(522,520,328),
                              (854,0,162),(862,0,162),(874,0,162)]):
   cam=Sensor(960,(x,y,490,212))
   for j,style in enumerate(('crop','full')):
    controls.PREVIEWS=style
    im=cam.rgb(f)
    place(im,i,j,f,style)
   b.budget()
 finally:controls.PREVIEWS=keep
 sheet.save(b.path('proof/miniatures.jpg'),quality=96,subsampling=0)
 print('Photo miniature',controls.preview_box(),'bank miniature',controls.miniature(controls.MAIN))

def name_proof():
 import binding
 modes=['carry','brake','reveal','still']
 keep=binding.LETTERING
 sheet,put=paper(416,181,4,7)
 try:
  for j,style in enumerate(modes):
   b.budget()
   binding.LETTERING=style
   for i,f in enumerate((858,860,862,863,865,866,870)):
    x,y=binding.layer_name(f)
    if style=='reveal' or style=='still':x=83
    px=max(0,min(1920-416,int(binding.S*x)-20))
    py=int(binding.OPEN+binding.S*y)-91
    cam=Sensor(1920,(px,py,416,181))
    im=cam.rgb(f)
    put(im,i,j,f,style)
 finally:binding.LETTERING=keep
 sheet.save(b.path('proof/reveal.png'))

def instrument():
 width=384
 total=4
 h=380
 sheet,place=paper(width,h,total,2)
 keep=retouch.WHEEL
 try:
  for j,f in enumerate((640,661,681,707)):
   b.budget()
   for i,yes in enumerate((False,True)):
    retouch.WHEEL=yes
    surf=sk.Surface(width,h)
    c=surf.getCanvas()
    c.clear(controls.BAR)
    with at(c,0,0,width/420,0,0,70):retouch.inspector(c,*retouch.first_values(f))
    x=Image.fromarray(srgb(surf))
    place(x,i,j,f,str(f))
 finally:retouch.WHEEL=keep
 sheet.save(b.path('proof/two-hues.jpg'),quality=96,subsampling=0)
 # The display spectrum starts with the same pure six hues at every angle.
 # Compare every integer degree to the treatment applied to the photograph.
 angles=np.arange(360,dtype=np.float32)
 base=np.asarray([[retouch.adjusted(i,0,0,0)for i in range(360)]],dtype=np.uint32)
 def rgb(q):return np.stack([((q>>k)&255)for k in (16,8,0)],axis=-1).astype(np.uint8)
 for grade in (0,1,2,3,4,5,6):
  h,s,l=plate.look(grade)
  changed=np.asarray([[retouch.adjusted(i,-h,s,l)for i in range(360)]],dtype=np.uint32)
  err=abs(rgb(changed).astype(np.int16)-plate.transform(rgb(base),h,s,l).astype(np.int16))
  print('Wheel',grade,'mean RGB difference',round(float(err.mean()),3),'peak',int(err.max()))
  assert err.max()<=3

if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 import sys
 if 'name' in sys.argv:name_proof()
 else:
  chapters()
  instrument()
