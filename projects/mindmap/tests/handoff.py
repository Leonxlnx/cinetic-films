"""Follow the colored apertures through the first physical fold.

Both models spend seven frames at the same scale. The test checks a
one-frame discontinuity at the edge of the old glass model, and the slower
correction of a three-pixel thickness difference at the top and bottom.
All versions keep the complete feature mark, center, curve and score.
"""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from preview import *
import retina
END='    return mix(color*(1.-shadow),lit,visible*soft(55.753,55.917,t));'
BLEND='''    // Retire the entire illuminated layer, including the halo beyond the edge.
    if(t<=55.917){
        vec3 first=mix(ink*(1.-shadow),lit,visible);
        return mix(color,first,soft(55.753,55.917,t));
    }
    return mix(color*(1.-shadow),lit,visible);'''
WALL='    float wall=1.39167-.00834*mod(k,2.);'
FIT='    float wall=mix(1.4,1.39167-.00834*mod(k,2.),flex);'
ROUTES={'over':(END,WALL),'through':(BLEND,WALL),'match':(BLEND,FIT)}
def replace(code,key):
    for candidate in (END,BLEND):
        if candidate in code:
            code=code.replace(candidate,ROUTES[key][0])
            break
    else:raise ValueError('Check plate handoff')
    for candidate in (WALL,FIT):
        if candidate in code:return code.replace(candidate,ROUTES[key][1])
    raise ValueError('Check fold height')
class Profile(Native):
    variant='over'
    def load(self,name,blocks):
        if name!='close':return super().load(name,blocks)
        key=name+self.variant
        if key not in self.passes:
            original='\n'.join(source(f) for f in blocks)
            self.passes[key]=self.pipeline(replace(original,self.variant))
        return self.passes[key]
FIRST_F,LAST_F=2362,2378
def detail(pic):
    # Isolate the top of red and the bottom of green at native size.
    return np.vstack([pic[y-14:y+14,x-72:x+72,:] for y,x in ((246,750),(834,960))])
def comparison(folder):
    stage=Profile()
    folder.mkdir(exist_ok=True,parents=True)
    records={};images={};mobile={}
    for name in ROUTES:
        path=folder/(name+'.mp4')
        stream=encode(path,**AVC)
        stage.variant=name
        try:
            for f in range(FIRST_F,LAST_F):
                guard.budget(folder,10);stream.stdin.write(stage.frame(f))
        finally:
            stream.stdin.close()
            if stream.wait():raise OSError('Fold')
        master.check(path,LAST_F-FIRST_F)
        rows={}
        before=None;change=None
        for i,pic in retina.frames(path,0,LAST_F-FIRST_F,native=True):
            f=FIRST_F+i
            crop=detail(pic)
            rows[f]=dict()
            images[f,name]=cv.resize(crop,None,fx=2.,fy=2.,interpolation=cv.INTER_NEAREST)
            mobile[f,name]=cv.resize(pic,(384,216),interpolation=cv.INTER_AREA)[:,108:274].copy()
            current=crop[:,:,1:].astype('f')
            if before is not None:
                step=current-before
                rows[f]['step']=round(float(np.abs(step).mean()),4)
                rows[f]['peak']=round(float(np.abs(step).max()),4)
                if change is not None:
                    rows[f]['turn']=round(float(np.abs(step-change).mean()),4)
                change=step
            before=current
        records[name]=rows
        print(name,'around the last glass frame',[(i,rows[i]['step'],rows[i]['peak']) for i in range(2365,2374)],flush=True)
    board(F/'handoff.png',[images[f,k] for f in range(2363,2374) for k in ROUTES],3)
    board(F/'handoff-phone.png',[mobile[f,k] for f in (2363,2367,2370,2371,2373,2376) for k in ROUTES],3)
    master.write(folder/'step.json',records)
if __name__=='__main__':comparison(C/'handoff')

