"""Track the pullback across the complete composer."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import conversation as q
from paper import *
from clockwork import EXPOSURE,FPS
original=q.lens
AX=q.SEND_AXIS
EYE=(1102.,493.,4.054)
FULL=(1762.,557.,.704)
CHOICES=[
 [],
 [(8.03,2152.,550.,.934),(8.163,*FULL),(8.224,*FULL),(8.405,1498.,536.,2.192),(8.577,1118.,496.,3.978)],
 [(8.044,1987.,551.,.841),(8.135,*FULL),(8.251,*FULL),(8.422,1397.,527.,2.438),(8.568,1120.,493.,3.911)],
 [(8.114,1835.,564.,.737),(8.227,*FULL),(8.342,1645.,546.,1.367),(8.495,1294.,510.,3.18),(8.62,1109.,493.,4.041)],
 [(8.05,2275.,568.,.948),(8.185,*FULL),(8.229,*FULL),(8.385,1453.,530.,2.047),(8.61,1115.,495.,4.021)],
 [(8.145,1796.,579.,.725),(8.233,*FULL),(8.359,1564.,557.,1.505),(8.526,1193.,511.,3.482),(8.619,1107.,495.,4.038)]]
def lens(t,i=0):
    if not i or not 7.804<t<8.714:return original(t)
    a,b,k=original(7.804)
    x,y,z=hermite(t,[(7.804,a+AX*k,b,k),*CHOICES[i],(8.714,*EYE)])
    return x-AX*z,y,z
def render(c,event):
    i,t=event
    q.lens=lambda t:lens(t,i)
    try:q.first(c,t)
    finally:q.lens=original
def measure(i):
    cut=0;wide=0;full=0
    F=[]
    for f in range(469,523):
        t=f/60
        x,y,z=lens(t,i)
        if x-209*z>=42 and x+2279*z<=1878:full+=1
        if x+9*z<=0 and x+268*z>0:cut+=1
        if x+9*z>=29 and x+1440*z<=1891 and z>=1.12:wide+=1
        delta=.5*EXPOSURE/FPS
        a,b,k=lens(t-delta,i)
        r,s,o=lens(t+delta,i)
        u=max(-209.,-x/z)
        v=min(2279.,(1920.-x)/z)
        edge=max(abs((a+u*k)-(r+u*o)),abs((a+v*k)-(r+v*o)))
        F.append((round(edge,2),f))
    print(i,'whole frames',full,'large type',wide,'chip cut',cut,'max visible travel',max(F))
if __name__=='__main__':
    for i in range(len(CHOICES)):measure(i)
