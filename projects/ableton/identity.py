"""The two title compositions. Placement uses the centre of the official mark."""
from typekit import *
from clockwork import *
from rhythms import YELLOW,BG
from dataclasses import dataclass

@dataclass(frozen=True)
class Placement:
    x:float
    y:float
    w:float

OPENING_ID=Placement(175.,281.,96.)
LOCKUP=Placement(632.,418.,267.)

def intro_title(c,b,anchor=OPENING_ID):
    p=arrival(b,2.139,2.694,2.86)
    q=arrival(b,2.14,2.97,2.51)
    x,y=anchor.x,anchor.y
    title(c,'One hit.',x-52.,y+160.+9.*(1.-p),176.,PAPER,'Jost620',-.022,0.,p)
    mark(c,x,y+14.*(1.-q),anchor.w,YELLOW,q)
    title(c,'Ableton Live 13',x+85.,y-1.+14.*(1.-q),65.,YELLOW,'Jost620',-.02,0.,q)

def reveal(c,b,a):
    p=arrival(b,a,a+.881,2.84)
    t=smooth(b,a+.11,a+1.02,1.77)
    title(c,'Live 13',1145.+96.*(1.-p),418.,186.,PAPER,'Jost620',-.03,.5,p)
    title(c,'Step Sequencer',960.,648.+41.*(1.-t),162.,YELLOW,'Jost620',-.029,.5,t)

