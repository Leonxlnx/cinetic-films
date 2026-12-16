"""Absolute-time direction. The only clock is the source picture index."""
from words import *
import intro,demo,splice,cards,audition,ending

SHOTS=[
    (0,intro.draw_intro),
    (373,demo.draw_demo),
    (1082,splice.draw_splice),
    (1554,cards.draw_cards),
    (1842,audition.draw_audition),
    (2112,ending.draw_ending),
]
def frame(c,f):
    if not 0<=f<LENGTH:raise ValueError(f)
    for a,handler in reversed(SHOTS):
        if f>=a:return handler(c,f)

def picture(f,width=1920):
    assert width%16==0
    s,c=layer(width,width*9//16,CANVAS)
    c.scale(width/W,width/W)
    frame(c,f)
    return pixels(s.makeImageSnapshot())

if __name__=='__main__':
    f=int(sys.argv[1])
    width=int(sys.argv[2]) if len(sys.argv)>2 else W
    jpg(PROOF/f'film-{f}.jpg',picture(f,width),98)
