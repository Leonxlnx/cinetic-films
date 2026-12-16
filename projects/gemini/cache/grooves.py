from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(D))
from sequence import *
def views():
    s=Stage(736)
    rows=[]
    for f,x,y in [(0,67,31),(10,361,115),(23,389,93),(49,316,72)]:
        guard.budget(D)
        t=f/60.
        s.start(t);s.temporal=.0
        acts.programme(s,t)
        trio=[]
        for shader in ('concert.glsl','cache/continuous.glsl','cache/vinyl.glsl'):
            s.frame()
            s.screen(s.color,shader,dict(ink=s.bank[('act',2)]),act=2,phase=t,variant=0,live=1)
            s.grain=.0;s.resolve(1.)
            trio.append(s.read()[y:y+283,x:x+323])
        result=np.hstack(trio)
        result[-1]=146
        rows.append(result)
    Image.fromarray(np.vstack(rows)).save(D/'cache'/'grooves.png')
if __name__=='__main__':views()
