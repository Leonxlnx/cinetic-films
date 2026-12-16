"""Locate large reversals in moving color and brightness.

This is an editorial search, not a medical, perceptual or safety test.
Average a 384-wide image to 192 columns. Estimate how much of that area went
up then down, or down then up, by at least 48 code values each way. A wiping
edge should have little coverage. A tight stripe pattern or changing screen
direction may have high coverage without a visible full-screen flash.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
import master
from space import *

STEPS=(1,2,3,5,8)
RADIUS=max(STEPS)
LEVEL=48
W,H=192,108

def opponent(pic):
    thumb=cv.resize(pic,(W,H),interpolation=cv.INTER_AREA)
    blue,green,red=cv.split(thumb.astype('i2'))
    y=((blue-green)*9+(red-green)*27)//128+green
    return (y,(red-green)//2)
def excursion(l,c,r):
    a=c-l;b=c-r
    bright=np.count_nonzero(np.minimum(a,b)>LEVEL)
    dim=np.count_nonzero(np.maximum(a,b)<-LEVEL)
    return (round((bright+dim)/(H*W),6),round(max(bright,dim)/(H*W),6))

class Watch:
    def __init__(self):
        self.small={};self.rgb={};self.rows=[]
        self.best={}
    def add(self,f,pic):
        self.rgb[f]=pic
        self.small[f]=opponent(pic)
        center=f-RADIUS
        record={}
        for delta in STEPS:
            l,c,r=center-delta,center,center+delta
            if l not in self.small:continue
            for i,ch in enumerate(('brightness','color')):
                field=ch+str(delta)
                amount,signed=excursion(self.small[l][i],self.small[c][i],self.small[r][i])
                if field not in self.best or amount>self.best[field][0]:
                    self.best[field]=(amount,center,signed,np.hstack([self.rgb[t] for t in (l,c,r)]))
                record[field]=[amount,signed]
        if record:
            record.update(frame=center)
            self.rows.append(record)
        self.rgb.pop(f-2*RADIUS,None)
        self.small.pop(f-2*RADIUS,None)
    def finish(self,folder,slug):
        summary={k:dict(frame=f,fraction=area,shared_direction=coherent)
                 for k,(area,f,coherent,_) in self.best.items()}
        master.write(folder/(slug+'.json'),dict(threshold=LEVEL,peak=summary,samples=self.rows))
        for name in ('brightness','color'):
            strips=[self.best[name+str(delta)][-1] for delta in STEPS if name+str(delta) in self.best]
            if strips:
                cv.imwrite(str(folder/(slug+'-'+name+'.png')),np.vstack(strips),
                           [cv.IMWRITE_PNG_COMPRESSION,1])
        return summary
def lens(pics,folder,slug):
    tracker=Watch()
    for f in sorted(pics):tracker.add(f,pics[f])
    return tracker.finish(folder,slug)
if __name__=='__main__':
    import retina
    file=ROOT/sys.argv[1]
    (C/'lens-test').mkdir(exist_ok=True)
    result=lens(dict(retina.frames(file,134,184)),C/'lens-test',file.stem+'-turn')
    print(result)
