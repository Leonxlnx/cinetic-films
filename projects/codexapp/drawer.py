"""The product's project sidebar. Its name is also the endpoint of the opening line."""
from desktop import *
TX=88.5
TY=84.2
TEM=20.58
TTRACK=-.023
def sidebar(g,k,title=1.):
    right=RAIL+375.*k
    edge=0xdedee3
    d=g.group(clip=(RAIL,HEAD,375.*k,DH-HEAD))
    d.tile(RAIL,HEAD,375.,DH-HEAD,.0,0xfafafa)
    d.tile(right-.91,HEAD,.91,DH-HEAD,.0,edge)
    # The sidebar clips horizontally when it closes. Keep the title baseline in place.
    q=d.group(7.5*(1.-k),.0,a=smooth(k,.19,.95))
    if title>0.:q.text('Codex',TX,TY,TEM,'display',0x29292c,title,track=TTRACK)
    q.symbol('1/15',171.3,TY+1.,16.8,0x535356)
    for i,ic in enumerate(('nav-sort','nav-search','nav-panel')):
        q.symbol(ic,350.+i*32.1,TY,22.,0x525255)
    q.symbol('nav-new',98.,133.4,22.,0x232326)
    q.text('New chat',116.7,133.7,16.3,'text',FG,track=-.011)
    q.text('Pinned',88.7,192.,16.3,'display',0x959597,track=-.009)
    q.symbol('nav-pin-folder',98.,227.,22.,0x454549)
    q.text('aster',117.,227.,16.1,'text',0x27272c,track=-.008)
    q.tile(79.,245.,356.,36.,10.,0xe9e9eb)
    q.text('Aster identity',116.,263.,16.15,'text',0x27272c,track=-.008)
    q.symbol('nav-filearrow',376.,263.,21.,0x707073)
    q.symbol('nav-branch',406.,263.,21.,0x707073)
    q.text('Update type scale',116.,300.,16.15,'text',0x363639,track=-.008)
    q.text('Check page contrast',116.,337.,16.15,'text',0x363639,track=-.008)
    q.text('Recents',88.7,388.,16.3,'display',0x9e9ea0,track=-.009)
    for i,txt in enumerate(('Preview mobile layout','Inline the site icon','Run accessibility checks')):
        q.text(txt,89.,425.+37*i,16.15,'text',0x5b5b5d,track=-.008)
    g.tile(right,HEAD,4.+28.*(1.-k),DH-HEAD,.0,0x0b1021,.014*(1.-k),blur=8.)
