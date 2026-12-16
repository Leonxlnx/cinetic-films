from source import R, guard
import numpy as np, cv2 as cv, subprocess as sp
cv.setNumThreads(1)
guard.budget(R,10)
small=R/'plates/small'
small.mkdir(exist_ok=True)
src=R/'plates/ep05.mp4'
def extract():
 proc=sp.Popen(['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','2','-i',str(src),'-an','-filter_threads','1','-vf','scale=960:540:flags=area:in_color_matrix=bt709:out_range=full','-f','rawvideo','-pix_fmt','bgr24','pipe:1'],stdout=sp.PIPE)
 data=[]
 sheet=np.zeros((6*180,5*320,3),np.uint8)
 for i in range(750):
  if i%100==0:print('Source',i,flush=True);guard.budget(R,10)
  pic=np.frombuffer(proc.stdout.read(960*540*3),np.uint8).reshape(540,960,3)
  cv.imwrite(str(small/('%03d.jpg'%i)),pic,[cv.IMWRITE_JPEG_QUALITY,96])
  hot=(pic[:,:,2].astype(float)-pic[:,:,0])>125
  y,x=np.nonzero(hot)
  data.append((i,x.size,x.mean(),y.mean(),np.percentile(y,.75)))
  if i%25==0:
   a=i//125;b=(i//25)%5
   cell=cv.resize(pic,(320,180),interpolation=cv.INTER_AREA)
   cv.putText(cell,str(i),(6,23),cv.FONT_HERSHEY_DUPLEX,.55,(255,255,255),1,cv.LINE_AA)
   sheet[180*a:180*(a+1),320*b:320*(b+1)]=cell
 assert proc.wait()==0
 cv.imwrite(str(R/'review/vent.jpg'),sheet,[cv.IMWRITE_JPEG_QUALITY,94])
 np.save(str(R/'data/vent.npy'),data)
if __name__=='__main__':extract()
