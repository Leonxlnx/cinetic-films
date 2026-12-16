"""Visual and speed check of the shot branch on a few difficult exposures."""
from render import *
from screen import proof
def runs():
    for a,b in [(330,343),(434,440),(516,523),(620,625),(778,786)]:
        export('lift',a,b,f'cuts/short-{a}.mp4',960,'review','cuts/score-D.wav',False,True)
def deck():
    frames=[298,341,353,372,403,422,435,459,489,494,519,535,558,572,573,581,600,612,622,640,662,683,696,710,741,748,749,762,781,782,794,842]
    proof('lift',frames,400,4,'lift-C',960)
if __name__=='__main__':
    from mix import audition
    audition()
    deck()
    runs()

