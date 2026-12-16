from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(D))
from sequence import *
def views():
    s=Stage(352)
    rows=[]
    for f in [148,153,158,161,165,170,174,177,179,181]:
        guard.budget(D)
        t=f/60.
        s.start(t);s.temporal=.0
        acts.programme(s,t)
        before,after=s.bank['crossing']
        plates=dict(fromPlate=before.color_attachments[0],toPlate=after.color_attachments[0])
        trio=[]
        for shader in ('joint.glsl','cache/orbital.glsl','cache/inked.glsl'):
            s.frame()
            s.screen(s.color,shader,plates,cut=0,edge=t)
            s.grain=.0;s.resolve(1.)
            trio.append(s.read())
        result=np.hstack(trio)
        result[-1]=146
        rows.append(result)
    Image.fromarray(np.vstack(rows)).save(D/'cache'/'apertures.jpg',quality=96,subsampling=0)
if __name__=='__main__':views()
