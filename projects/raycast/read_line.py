"""Measure the readable portion of the moving product line after AVC.

Rasterize the intended letter ink by itself, in a small transient mask. For
each encoded picture count missing core pixels and dark intrusions into
the immediate space around that ink. Thresholds leave room for subframe
exposure and luma quantization. No movie or frame files are created here.
"""
from paint import *
from brand import CREAM
from jump import claim

class Phrase:
    def __init__(self,width):
        self.z=width/W
        a,b,d,f=[int(round(v*self.z))for v in (518,456,1402,751)]
        self.box=(a,b,d,f)
        self.s,self.c=dest(d-a,f-b,CREAM)
        self.c.translate(-a,-b)
        self.c.scale(self.z,self.z)
        self.edge=np.ones((5,5),'uint8')
        r=2*round(6*self.z)+1
        self.margin=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(r,r))
        self.stats=[]

    def compare(self,t,rgb):
        if not 1183<=t<1330:return
        a,b,d,f=self.box
        self.c.clear(argb(CREAM))
        claim(self.c,t,True)
        design=self.s.makeImageSnapshot().toarray()
        observed=cv2.cvtColor(rgb[b:f,a:d],cv2.COLOR_BGR2GRAY)
        ref=cv2.cvtColor(design,cv2.COLOR_BGRA2GRAY)
        core=cv2.compare(ref,64,cv2.CMP_LT)
        actual=cv2.compare(observed,118,cv2.CMP_LT)
        support=cv2.compare(ref,198,cv2.CMP_LT)
        total=cv2.countNonZero(core)
        miss=total-cv2.countNonZero(cv2.bitwise_and(core,actual))
        ring=cv2.subtract(cv2.dilate(support,self.margin),cv2.dilate(support,self.edge))
        touch=cv2.countNonZero(cv2.bitwise_and(ring,actual))
        score=1.-miss/max(total,1)
        self.stats.append((t,total,miss,touch,score))

    def result(self):
        if not self.stats:return {}
        readings=self.stats
        worst=min(readings,key=lambda r:r[-1])
        closest=max(readings,key=lambda r:r[3])
        return dict(start=readings[0][0],stop=readings[-1][0]+1,frames=len(readings),
                    lowest_ink_agreement=round(worst[-1],8),at_frame=worst[0],
                    most_missing_core_pixels=max(r[2]for r in readings),
                    dark_intrusions=closest[3],most_at=closest[0],
                    min_core=min(r[1]for r in readings),max_core=max(r[1]for r in readings))
def stationary(f):
    from film import Raster
    q=Phrase(W)
    r=Raster(W,'crisp')
    frame=r.expose(f)
    q.compare(f,cv2.cvtColor(frame,cv2.COLOR_BGRA2BGR))
    print(q.result())
if __name__=='__main__':stationary(int(sys.argv[1]))
