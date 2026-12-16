"""Native snapshots of the transfer from the full stop through the d, P and B."""
from contacts import *
from PIL import Image,ImageDraw
import cv2 as cv
cv.setNumThreads(1)
class Relay(Markers):
    def title(self,i,origin,em,**q):
        if i==self.pick:
            self.card=origin,em,q
    def watch(self,i,t):
        self.pick=i
        self.resolve(t)
        x,r,a=self.xy[i]
        p,z,item=self.card
        center=(item['stop']-p)/z
        width=self.view['zoom']*z
        return center,r/width,a,item['sweep'][0],width,x
def textmat(i):
    tex,_=alpha(HEADS[i],'Semibold',HEAD_LS,em=532,h=1.32)
    rings,_=cv.findContours(np.uint8(tex>=128),cv.RETR_CCOMP,cv.CHAIN_APPROX_NONE)
    result=[]
    for p in rings:
        q=(p[:,0,:]-[4,tex.shape[0]*.5])/532.
        if cv.pointPolygonTest(q.astype('f4'),tuple(HOLES[i]),False)>0:result.append(q)
    return min(result,key=len)

from blurstudy import Detail
def closeup(scene,i,f,relay):
    center,r,a,stress,width,x=relay.watch(i,f/60.-26.25)
    scene.zone(*x)
    pic=Image.frombytes('RGB',scene.crop,scene.expose(shutter(f)))
    edge=textmat(i)
    delta=edge-center
    gate=stress*np.exp(-9.*(delta[:,0]/(702./532.))**2)
    delta[:,0]*=1.+gate*.16
    delta[:,1]-=gate*.103*(702./532.)
    clearance=(cv.pointPolygonTest(delta.astype('f4'),(0.,0.),True)-r)*width
    return pic,dict(frame=f,xy=rounded(x),radius=round(r*width,2),aperture_px=round(clearance,2),alpha=round(a,4))
if __name__=='__main__':
    scene=Detail(304)
    w,h=scene.crop
    sheet=Image.new('RGB',(3*w,5*(h+20)),(33,34,41))
    d=ImageDraw.Draw(sheet)
    relay=Relay()
    record={}
    for i,target in enumerate((1726,1748,1771)):
        for j,f in enumerate((target-5,target,target+6,target+10,target+12)):
            budget(ROOT)
            pic,item=closeup(scene,i,f,relay)
            margin=item['aperture_px']
            record[str(f)]=item
            x,y=i*w,j*(h+20)
            sheet.paste(pic,(x,y))
            d.text((x+4,y+h+1),f'F{f}   {margin} px',fill='white')
    sheet.save(V/'punctuation-crossing.png')
    save(V/'punctuation-crossing.json',dict(samples=record,
        method='Crops use the nearest frame and full 160 degree shutter. The margin estimates the nearest edge of the selected counter at the middle of that exposure, from the 532-pixel mask under the page deformation. Negative margin means the dot is passing back through the ink.'))
