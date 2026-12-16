"""Follow the two vertical strokes through their different accents.

The unlit third aperture is supposed to arrive behind them. Check the
clearance of the first two separately, using their rounded support curves.
The calculation begins after the small SDF-to-rectangle transition.
"""
from pathlib import Path
import math,sys
sys.path.insert(0,str(Path(__file__).parents[1]))
from preview import *
ANCHOR='        origin.y-=kick*(164.-k*158.);'
MOVES={
    'original':ANCHOR,
    'swing':ANCHOR+'''
        // The foot of the tilted l clears the still-yellow second stroke.
        if(j==0)origin.x-=30.*kick;''',
    'tight':ANCHOR+'''
        if(j==0)origin.x-=35.*kick*kick;''',
}
def change(code,name):
    for line in reversed(list(MOVES.values())):
        if line in code:return code.replace(line,MOVES[name])
    raise ValueError('Check the current l trajectory')
def rails(t,j,name):
    b=ease(t,54.32+.31*j,55.68+.053*j)
    contact=54.895+.472*j
    strike=math.exp(-((t-contact)/.18)**2)
    kick=math.sin(math.pi*b)
    lens=.964*1.052*.949
    x=mix((-143.96 if j==0 else -4.98)*lens,(j-1.)*210.,b)
    if j==0:x-=dict(original=0.,swing=30.*kick,tight=35.*kick*kick)[name]
    w=mix(55.68*lens,88.,b)*(1.+.096*strike)
    h=mix(186.72*lens,294.,b)*(1.-.071*strike)
    r=mix(1.,72.,b)
    tilt=.28*(j-1.)*kick
    distance=(w-r)*abs(math.cos(tilt))+(h-r)*abs(math.sin(tilt))+r
    return x-distance,x+distance
def clearance():
    stats={}
    for name in MOVES:
        turns=[]
        for t in np.arange(54.465,55.84,.001):
            gap=rails(t,1,name)[0]-rails(t,0,name)[1]
            turns.append((float(gap),float(t)))
        best,t=min(turns)
        stats[name]=dict(min_horizontal=round(best,4),frame=frame(t),
                         crossings=[frame(beat(f)) for f in range(frame(54.465),frame(55.84))
                                    if rails(beat(f),1,name)[0]<rails(beat(f),0,name)[1]])
    return stats
class Trajectory(Native):
    variant='original'
    def load(self,name,blocks):
        if name!='close':return super().load(name,blocks)
        key=name+self.variant
        if key not in self.passes:
            original='\n'.join(source(f) for f in blocks)
            self.passes[key]=self.pipeline(change(original,self.variant))
        return self.passes[key]
def study(folder):
    folder.mkdir(exist_ok=True,parents=True)
    stats=clearance()
    print('Stroke projections',stats,flush=True)
    stage=Trajectory(960)
    picks=(2302,2312,2318,2323,2327,2332,2336,2340,2344,2348,2353,2361)
    shots={};pocket={}
    for name in MOVES:
        stage.variant=name
        for f in picks:
            guard.budget(folder,10)
            raw=stage.frame(f,.78)
            pic=np.frombuffer(raw,'u1').reshape(540,960,3)[:,:,::-1]
            shots[name,f]=pic[126:386,286:546].copy()
            pocket[name,f]=cv.resize(pic,(352,198),interpolation=cv.INTER_AREA)
    master.write(folder/'stems.json',dict(order=list(MOVES),stats=stats,frames=picks))
    board(F/'stem-phone.png',[pocket[k,f] for f in (2312,2318,2327,2332,2340,2348) for k in MOVES],3)
    board(F/'stem-gap.png',[shots[k,f] for f in (2323,2327,2332,2336,2340) for k in MOVES],3)
if __name__=='__main__':study(C/'read')
