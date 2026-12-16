from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import threads as th,gate,interface as ui
from sequence import *
def vector(t):
    if t<15.:return gate.question(ui.prompt_cam(),t)
    if t<26.:return gate.table(ui.answer_cam(),t)
    ox,oy,oz=ui.answer_cam()(TRANSIT).tolist()
    bx,by=th.bar()
    z=math.exp(float(th.fall()(np.clip(t,TRANSIT,th.DIVE))))
    p=ee(TRANSIT,26.975,t)
    x=mix(ox+oz*bx,.0,p);y=mix(oy+oz*by,.0,p)
    return x,y,z,.0
def image(s,n,f,advanced):
    s.frame();s.temporal=.421/(n*FPS)
    for j,k in enumerate(pattern(n)):
        delta=((j+.5)/n-.5)*.421
        t=max(0.,(f+delta)/FPS)
        draw=ui.query if t<15. else ui.response if t<26. else th.click
        if advanced:gate.project(s,t,k,draw,vector)
        else:ui.planar(s,t,k,draw)
        s.resolve(1./n)
    return s.read()
def review(frames,n=2):
    started=time.monotonic();s=Stage(480)
    board=Image.new('RGB',(965,len(frames)*275-5),(24,38,47))
    for j,f in enumerate(frames):
        guard.budget(D)
        for k in (0,1):
            v=image(s,n,f,k)
            board.paste(Image.fromarray(v),(485*k,j*275))
    board.save(D/'cache/gatemove.png')
    print(round(time.monotonic()-started,3))
if __name__=='__main__':review([891,1503,1616,1626])
