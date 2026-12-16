"""Give the generated prompt a longer read before the answer is left alone.

For a centered phone proof, the camera follows the width of the exact app panel
while the notebook scrolls by one line. The selected words land in the original
pixel positions by b40.48. Test three second gestures against the guitar.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from preview import *
PLANS={
 'follow':(38.713,39.738,236.,32.),
 'late':  (39.207,40.502,236.,32.),
 'fixed': (39.112,40.303,0.,50.),
}
def timings(args):
    a,b,y,s=args
    print('Second pass',tuple(round((i*BEAT+FIRST)*60) for i in [a,(b+a)*.5,b]),
          'prompt',round((a-34.79)*BEAT,3),'reply',round((41.715-b)*BEAT,3),flush=True)
    pixels=[]
    for f in range(frame(36.8),frame(41.55)):
        t=beat(f)
        k=ease(t,36.983,38.076)
        j=ease(t,a,b)
        scroll=s*k+(593.-s)*j
        follow=y*(k-j)
        pixels.append((scroll+follow,follow,scroll))
    print('Max speaker, header, clip speeds px/frame',np.round(np.abs(np.diff(pixels,axis=0)).max(axis=0),2),flush=True)
def version(spec):
    a,b,y,s=spec
    return f'''    float pan=ease(36.983,38.076,t);
    // Keep prompt and answer in the same frame up to the guitar accent.
    float settle=ease({a},{b},t);
    float scroll={s}*pan+(chatScroll-{s})*settle;
    float follow={y}*(pan-settle);'''
def alter(source,spec):
    start=source.index('    float pan=ease(36.983,38.076,t);')
    here=source[start:source.index('\n    float lean=',start)]
    near='    p.y-=lean*151.;'
    assert here in source and near in source
    if 'p.y+=follow;' in source:return source.replace(here,version(spec))
    return source.replace(here,version(spec)).replace(near,near+'\n    p.y+=follow;')
class Experiment(Native):
    variant='follow'
    def load(self,name,blocks):
        if name!='respond':return super().load(name,blocks)
        key=name+self.variant
        if key not in self.passes:
            original='\n'.join(source(f) for f in blocks)
            changed=alter(original,PLANS[self.variant])
            self.passes[key]=self.pipeline(changed)
        return self.passes[key]
def screen_variants(folder,out_time):
    stage=Experiment(768)
    pics={}
    score=C/'release'/'score.wav'
    keys=list(PLANS)
    marks=times(36.986,37.546,37.836,38.613,38.962,39.236,39.595,39.861,40.191,40.891,41.674)
    for name,args in PLANS.items():
        timings(args)
        stage.variant=name
        for f in marks:
            if f%2:guard.budget(C,10)
            raw=stage.frame(f,.86)
            a=np.frombuffer(raw,'u1').reshape(stage.h,stage.w,3)[:,:,::-1]
            pics[name,f]=cv.resize(a,(352,198),interpolation=cv.INTER_AREA)
        if name in ('follow','late') and out_time()<177:
            clip(stage,folder,name,frame(34.085),frame(42.105),score,.72)
    board(F/'read.png',[pics[name,f] for f in marks for name in keys],len(keys))
if __name__=='__main__':
    if '--timing' in sys.argv:
        for args in PLANS.values():timings(args)
    else:
        t=time.monotonic()
        screen_variants(C/'release',lambda:time.monotonic()-t)
