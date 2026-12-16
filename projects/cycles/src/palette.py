"""Editorial color checks after delivery conversion.

Measure the interior of the actual title contours, not a guessed coordinate. The expected
palette is defined in RGB authoring space and is compared to the decoded Rec.709 picture.
"""
from ink import *
import opening as o,cycle as graph,hinge as h,intercom as i
import cv2
cv2.setNumThreads(1)
PICKS=(4,1045,2079,2616)
def interior(pixels,paintfn):
 height,width=pixels.shape[:2]
 d=Desk(width,height,bg=0)
 paintfn(d)
 coverage=np.ascontiguousarray(d.rgba()[:,:,3])
 box=cv2.boundingRect(coverage)
 x,y,w,t=box
 if w*t<3:raise AssertionError(box)
 a=coverage[y:y+t,x:x+w]
 # Erode beyond the 4:2:0 edge. Use the tightest central samples when a detail is very small.
 a=cv2.copyMakeBorder(a,1,1,1,1,cv2.BORDER_CONSTANT,value=0)
 inside=cv2.distanceTransform((a>=250).astype('u1'),cv2.DIST_L2,5)[1:-1,1:-1]
 edge=min(6.,max(1.,.73*float(inside.max())))
 where=inside>=edge
 return pixels[y:y+t,x:x+w][where]
def compare(name,match,rgb):
 if len(match)<4:raise ValueError((name,len(match)))
 target=np.asarray(rgb,'i2');seen=np.rint(np.median(match.astype('f4'),axis=0)).astype('i2')
 error=int(np.abs(seen-target).max())
 return {'swatch':name,'region_pixels':len(match),'expected':target.tolist(),'seen':seen.tolist(),'max_channel_delta':error}
def opening(colors,pixels):
 nx,ny=o.NUM.anchor()
 size=259./164.
 for j,part in enumerate(o.CHORUS):
  def path(d):
   with d.pose(X-nx*size,Y-ny*size,size):d.text(part,0xFFFFFFFF)
  colors.append(compare(o.CLIENTS[j]+' in Three',interior(pixels,path),channels(TRIO[j])))
def cycle(colors,pixels):
 for j in (2,5):
  colors.append(compare(('fix' if j==2 else 'cycle'),interior(pixels,lambda d:d.text(graph.THEME[j],0xFFFFFFFF)),channels(graph.HIGHLIGHT[j])))
def support(colors,pixels):
 for j in range(3):
  x,y,size,a,turn=h.apartment(2079.,j)
  expected=(0xFFC6CBFF,B,C)[j]
  if a<1.:
   dx=1620.-188.;dy=-70.-1190.
   u=((x-188.)*dx+(y-1190.)*dy)/(dx*dx+dy*dy)
   middle=color(i.BED,0xFF4F5FCC,.85)
   ground=color(color(i.NIGHT,i.BED,.18),middle,u/.49) if u<.49 else color(middle,color(i.BRIGHT,0xFF8592E7,.22),(u-.49)/.51)
   expected=color(ground,expected,a)
  sample=interior(pixels,lambda d:h.avatar(d,j,x,y,size,c=0xFFFFFFFF))
  colors.append(compare(o.CLIENTS[j]+' in reopen',sample,channels(expected)))
def signature_bounds(colors,pixels):
 # The SVG is the only object on the final matte.
 sample=interior(pixels,lambda d:signature(d,width=624.))
 colors.append(compare('signature',sample,(255,255,255)))
 colors.append(compare('matte',pixels[40:84,40:100].reshape(-1,3),channels(BLACK)))
def evaluate(f,pixels):
 checks=[]
 functions={4:opening,1045:cycle,2079:support,2616:signature_bounds}
 if f in functions:functions[f](checks,pixels)
 return checks
