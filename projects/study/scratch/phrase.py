"""Match two short chalk inscriptions against a visible period."""
from pathlib import Path
import sys
WORK=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
import guard
guard.gentle()
from score import *
from contacts import attack
TAKES=((1.713,1.93),(1.502,1.704),(1.589,1.796))
class Word(Studio):
    def __init__(self,j):
        super().__init__(1.5,24.915)
        self.phrase=TAKES[j]
    def place(self,t,action,*args,**kwargs):
        if action=='Same':t=ASSEMBLY+self.phrase[0]
        if action=='Pieces':t=ASSEMBLY+self.phrase[1]
        super().place(t,action,*args,**kwargs)
def render():
    clips=[];dry=[]
    for j in range(3):
        work=Word(j).run()
        wet=work.mix()
        for row in work.rows:
            if row['action'] not in ('Same','Pieces'):continue
            print(j,row['action'],work.start+row['attack_sample']/RATE)
        for group,y in [(clips,wet),(dry,work.effects)]:
            if group:group.append(np.zeros((at(.154),2)))
            group.append(y*fade(len(y),.017,.02))
    for label,seq in [('sum',clips),('effects',dry)]:
        x=np.concatenate(seq,axis=0)
        if len(x)>=5*RATE or abs(x).max()>=1.:raise ValueError((len(x),abs(x).max()))
        sf.write(WORK/'scratch'/('phrase-'+label+'.wav'),x,RATE)
if __name__=='__main__':render()
