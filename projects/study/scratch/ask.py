"""Try three framings with an unchanged, single-line question."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import conversation as q
from paper import *
import types
original=q.lens
WORD= q.width(q.chat.PROMPT,63.,'Text',-.017)
X0=q.X0
SEND_AXIS=q.SEND_AXIS
LENGTH=591.-X0
CX=LENGTH+.5*WORD
def still(i):
    if i==0:return original
    close=1.5455
    def focus(t):
        if not 5.745<t<8.234:return original(t)
        x,y,z=original(t)
        if i==1:
            # Follow the typing, stopping on just the words.
            return hermite(t,[
                (5.745,*original(5.745)),(5.929,192.,536.,4.395),
                (6.14,116.,533.,2.55),(6.314,32.,535.,2.283),
                (6.545,-138.,537.,1.937),
                (6.863,-348.,540.,1.56),
                (7.108,960.-CX*close,540.,close),
                (7.821,960.-CX*close,540.,close),
                (8.042,19.,560.,1.024),
                (8.234,*original(8.234))])
        if i==2:
            # Keep the trailing question and the cursor in frame. A
            # measured return lets the Study token back into the shot.
            return hermite(t,[
                (5.745,*original(5.745)),(5.929,192.,536.,4.395),
                (6.144,128.,534.,2.64),
                (6.341,-56.,535.,2.197),
                (6.593,-401.,535.,2.064),
                (6.858,-714.,538.,1.738),
                (7.051,-831.,540.,1.826),
                (7.286,-831.,540.,1.826),
                (7.585,960.-CX*close,540.,close),
                (7.851,960.-CX*close,540.,close),
                (8.061,36.,557.,1.014),
                (8.234,*original(8.234))])
        if i==3:
            return hermite(t,[
                (5.745,*original(5.745)),(5.929,192.,536.,4.395),
                (6.126,120.,535.,2.703),
                (6.331,4.,538.,2.241),
                (6.577,-425.,540.,2.033),
                (6.771,-435.,540.,1.636),
                (7.045,960.-CX*close,540.,close),
                (7.777,960.-CX*close,540.,close),
                (8.074,53.,552.,.932),
                (8.234,*original(8.234))])
        raise ValueError(i)
    return focus
def render(c,entry):
    i,t=entry
    q.lens=still(i)
    try:q.first(c,t)
    finally:q.lens=original
def measure(i):
    focus=still(i)
    pts=[]
    for f in range(354,499):
        t=f/60
        x,y,z=focus(t)
        word=q.text_at(f,q.INPUTS)
        width_current=q.width(word,63.,'Text',-.017)
        first_x=x+z*LENGTH
        last_x=first_x+z*width_current
        left=x+(336.-X0)*z-z*31.
        right=x+(563.-X0)*z
        pts.append((f,round(first_x),round(last_x),round(z,3),round(left),round(right)))
    print('View',i,'question only',sum(1 for f,a,b,z,l,r in pts if f>=420 and a>=.0 and b<1920. and r<0.),
          'full',sum(1 for f,a,b,z,l,r in pts if f>=420 and a>=.0 and b<=1920.),
          'max x',max(pts,key=lambda v:v[2]),'label cut',sum(1 for f,a,b,z,l,r in pts if l<0. and r>0.))
if __name__=='__main__':
    for i in range(4):measure(i)
