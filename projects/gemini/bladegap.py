"""Projected ink edges during the twelve-strip turn, in 1920-wide pixels."""
from pathlib import Path
import math,sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
from timing import FLIP,TITLE,FPS
def soft(x):
    x=np.clip(x,0.,1.);return x*x*(3.-2.*x)
def ease(x):
    x=np.clip(x,0.,1.);return x*x*x*(x*(x*6.-15.)+10.)
def projected(nx=69,nt=96):
    x_screen=np.linspace(-959.,959.,nx,dtype='f4')[:,None,None,None]
    t=np.linspace(FLIP,TITLE,nt,dtype='f4')[None,:,None,None]
    index=np.arange(12,dtype='f4')[None,None,:,None]
    ll=np.asarray([1.,1.,-1.,-1.],dtype='f4')
    zz=np.asarray([1.,-1.,1.,-1.],dtype='f4')
    section=index//4
    rib=index%4
    x=x_screen
    for _ in range(5):
        u=np.clip(x/1920.+.5,.0,1.)
        delay=.51*u+.092*section+.047*rib+.039*np.sin(2.*np.pi*u+section*1.89)
        arc=(t-FLIP-delay)/.557
        phase=np.pi*ease(arc)
        k=np.sin(phase)
        c=np.cos(phase)
        h=45.-1.3*k
        w=1.1+11.8*k
        depth=k*h*ll+c*w*zz
        z=depth+11.6*k*np.sin(.014*x+index*.714+3.16*t)
        perspective=1980./(1981.1-z)
        x=x_screen/perspective
    y=(index-5.5)*90.+c*h*ll-k*w*zz
    for pad in (.0,.11,.31,.52,.79,1.08):
        expand=np.where((arc<=0.)|(arc>=1.),.11,.0) if not pad else pad*(1.-soft((k-.058)/.294))
        pos=(y+expand*ll*c)*perspective
        gap=pos[:,:,1:].min(-1)-pos[:,:,:-1].max(-1)
        spin=np.maximum(k[:,:,1:].max(-1),k[:,:,:-1].max(-1))
        print('Original' if not pad else f'{pad:.2f} pad',flush=True)
        for low,high in ((.0,.047),(.047,.14),(.14,.28),(.28,.44)):
            mask=(spin>=low)&(spin<high)
            g=gap[mask]
            print(f'  {.5*(low+high):.2f}  positive {np.count_nonzero(g>.005):5d}/{len(g):5d} maximum {g.max():.4f} px')
if __name__=='__main__':projected()

