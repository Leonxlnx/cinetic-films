"""Contact or lift? Listen against the unmoved wooden return."""
from pathlib import Path
import sys,time,json
WORK=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
import guard
guard.gentle()
from score import *
from attacks import excerpt
class Test(Studio):
    def __init__(self,lift):
        super().__init__(1.49,39.017)
        self.lift=lift
    def place(self,t,action,*args,**kwargs):
        if action=='Sent':t+=self.lift
        return super().place(t,action,*args,**kwargs)
def render():
    clips=[];stems=[]
    for delay in (.0,.071,.19):
        desk=Test(delay).run()
        wet=desk.mix()
        dry=desk.effects*db(STAGE_GAIN)*fade(desk.n,.052,.197)
        for group,frame in zip([clips,stems],[wet,dry]):
            if group:group.append(np.zeros((at(.12),2)))
            group.append(frame)
        targets=[c for c in desk.rows if c['action'] in ('Sent','Last return')]
        for c in targets:
            x,p=excerpt(c)
            k=np.abs(x).max(axis=1).argmax()
            print(c['action'], 'peak frame', round(((k-p+c['attack_sample'])/RATE+desk.start)*60,2))
    for label,seq in [('sum',clips),('effects',stems)]:
        x=np.concatenate(seq,axis=0)
        if len(x)>=5*RATE:raise ValueError(len(x))
        print(label,len(x),abs(x).max())
        sf.write(WORK/'scratch'/('press-'+label+'.wav'),x,RATE)
if __name__=='__main__':render()
