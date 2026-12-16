"""Three rhythms for the active five unit rows. All other cues remain fixed."""
from pathlib import Path
import sys,time,json
WORK=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
import guard
guard.gentle()
from score import *
from attacks import excerpt
from crossing import timing
from scipy.optimize import brentq
def hit(v):
    return brentq(lambda p:timing(p)[2]-v,3.672,SLIDE)
class Test(Studio):
    def __init__(self,fall):
        super().__init__(1.515,27.633)
        self.fall=fall
    def place(self,t,action,*args,**kwargs):
        if action.startswith('Passing row '):
            j=int(action[-1])-1
            if self.fall==1:t=ASSEMBLY+hit(.1+.2*j)
            elif self.fall==2:t=ASSEMBLY+hit(.19+.2*j)
            print(action,round(t,5),round(t*60,2),round(5*timing(t-ASSEMBLY)[2],3))
        return super().place(t,action,*args,**kwargs)
def render():
    clips=[];stems=[]
    for take in (0,1,2):
        desk=Test(take).run()
        wet=desk.mix()
        dry=desk.effects*db(STAGE_GAIN-9.)*fade(desk.n,.052,.197)
        for group,frame in zip([clips,stems],[wet,dry]):
            if group:group.append(np.zeros((at(.166),2)))
            group.append(frame)
    for label,seq in [('sum',clips),('effects',stems)]:
        x=np.concatenate(seq,axis=0)
        if len(x)>=5*RATE:raise ValueError(len(x))
        print(label,len(x),abs(x).max())
        sf.write(WORK/'scratch'/('rows-'+label+'.wav'),x,RATE)
if __name__=='__main__':render()
