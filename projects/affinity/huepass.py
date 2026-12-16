"""Choose a moving crop for channel selection, grade and release."""
import bench as b
from cut import Sensor
from readiness import paper
import retouch
import os,sys
def alternate(views,frames,width=528,file='huepass'):
 h=width*9//16
 s=Sensor(width)
 sheet,place=paper(width,h,len(views),len(frames))
 old=retouch.VIEW
 for n,v in enumerate(views):
  retouch.VIEW=v
  for i,t in enumerate(frames):
   if i%3==0:b.budget()
   place(s.rgb(t),i,n,t,v)
 retouch.VIEW=old
 sheet.save(b.path('proof')/(file+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':
 assert os.getenv('CINETIC_JOB_CAPPED')
 if len(sys.argv)>1:
  alternate(sys.argv[1:],[630,637,647,657,666,679,700],448,'huepass-2')
 else:
  alternate(('plain','track','push'),[622,630,641,651,664,671,686,706],480)
