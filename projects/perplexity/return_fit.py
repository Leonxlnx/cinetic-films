"""Compare glyph advances during the handoff from the section to the card."""
from machine import *
from return_to_subject import *
def offsets(f):
    n=signal(f)
    p=curve(f,1862.,1923.,(.39,.02,.22,1.))
    x0=mix(960.-.5*study.FW,ANSWER_X,p)
    y=mix(study.P_Y,ANSWER_Y,p)
    sz=mix(study.PSIZE,AFTER_S,p)
    ls=mix(study.PLS,AFTER_LS,p)
    q=curve(f,2043.,2078.,(.35,.03,.48,1.))
    end=x0+width(TERM,sz,AFTER_WT,ls)-57.*q
    a=n.x-.5*width(WATCH,n.size,WATCH_WT,n.ls)
    return end,a,a-end,n.y-y+108.*q,n.alpha
if __name__=="__main__":
    print('centre gaps')
    for f in range(1903,1926):
        print(f, ' '.join('%7.2f'%v for v in offsets(f)))
    print('card',CARD)
    for f in range(2058,2086,2):
        n=signal(f)
        print(f, ' '.join('%7.2f'%v for v in (n.x,n.y,n.size,1.-smooth(f,2051.,2077.),crossing(f))))
