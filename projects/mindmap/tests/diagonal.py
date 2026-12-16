"""Follow the closing diagonal of the w on a narrow phone screen.

The w pulls away during the move of the second l. Derive a separating
axis between the original o and w contours. Check that the warp is monotone
and leaves all letters except the w unchanged. Compare three amplitudes
through exactly the same H.264 transform. Distances are between the nearest
centers of lit pixels with no chroma-channel separation.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from master_sample import *
LEFT,RIGHT=67,98
TARGET='    p.x+=extra*soft(12.8,-1.75-extra*n.x,cut);'
def split():
    p,q=tracking.outlines()[-2:]
    x,y,a,b=tracking.AXES[-1]
    normal=np.array([a,b])
    left=(p@normal).max()
    right=(q@normal).min()
    at=(left+right)*.5
    gap=right-left
    print('Tail bounds',round(float(left),3),round(float(right),3),
          'midpoint',round(float(at),3),'gap',round(float(gap),3),flush=True)
    assert gap>16 and gap-4.>12.*a*.5
    return round(float(at),3),round(float(gap*.5-2),3)
def change(mid,pad,delta):
    return TARGET+f'''
    // Let the w breathe as the second l leaves the baseline.
    float breathe={float(delta)}*power*pulse(1.9,.384,t);
    float right=dot(p,vec2(.9572,-.28935))-{mid};
    p.x-=breathe*soft(-{pad},{pad}+breathe*.9572,right);'''
class Track(Native):
    variant=0
    def load(self,name,blocks):
        if name!='scan':return super().load(name,blocks)
        key=name+str(self.variant)
        if key not in self.passes:
            original='\n'.join(source(f) for f in blocks)
            for before in reversed(list(self.lines.values())):
                if before in original:
                    original=original.replace(before,TARGET)
                    break
            else:raise ValueError('Check the w code')
            self.passes[key]=self.pipeline(original.replace(TARGET,self.lines[self.variant]))
        return self.passes[key]
def study(folder):
    folder.mkdir(exist_ok=True,parents=True)
    mid,pad=split()
    variants=(0,8.5,12.)
    stage=Track()
    stage.lines={d:change(mid,pad,d) if d else TARGET for d in variants}
    frames=(69,75,79,82,86,92)
    rows={};result={'mid':mid,'pad':pad,'variants':stage.lines}
    for d in variants:
        stage.variant=d
        path=folder/f'measure-{d}.mp4'
        pipe=encode(path,**AVC)
        try:
            for f in range(LEFT,RIGHT):
                guard.budget(folder,10);pipe.stdin.write(stage.frame(f))
        finally:
            pipe.stdin.close()
            if pipe.wait():raise OSError('Tail exposure')
        master.check(path,RIGHT-LEFT)
        info={}
        for i,pic in retina.frames(path,0,RIGHT-LEFT,native=True):
            f=LEFT+i
            small=cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)
            mobile=cv.resize(pic,(360,203),interpolation=cv.INTER_AREA)
            if f in frames:rows[f,d]=small[:,155:].copy()
            info[f]={name:contour_distances(p) for name,p in [('full',pic),('phone',small),('narrow',mobile)]}
        for key in ('full','phone','narrow'):
            failed=[f for f,k in info.items() if k[key]['count']!=6]
            size=min((k[key]['gaps'][-1],f) for f,k in info.items() if k[key]['count']==6)
            print('tail',d,key,'min',size,'check',failed,flush=True)
        result[str(d)]=info
    board(F/'ow.png',[rows[f,d] for f in frames for d in variants],len(variants))
    master.write(folder/'widths.json',result)
if __name__=='__main__':study(C/'fit')

