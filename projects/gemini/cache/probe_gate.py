from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import threads as th,gate,interface as ui
from sequence import *
def sample(s,n,f,advanced=False):
    s.frame();s.temporal=.421/(n*FPS)
    for j in range(n):
        k=(0.,0.)
        delta=((j+.5)/n-.5)*.421
        t=max(0.,(f+delta)/FPS)
        if advanced:show(s,t,k)
        else:
            draw=ui.query if t<15. else ui.response if t<26. else th.click
            ui.planar(s,t,k,draw)
        s.resolve(1./n)
    return s.read().astype('f4')
def check():
    started=time.monotonic();s=Stage(256)
    for f in (891,1616,1626):
        guard.budget(D)
        raw=sample(s,2,f)
        gate=sample(s,2,f,True)
        actual=sample(s,12,f)
        E=lambda x:round(float(np.sqrt(np.mean((x-actual)**2))),3)
        print(f,E(raw),E(gate),flush=True)
    print(round(time.monotonic()-started,3))
if __name__=='__main__':check()
