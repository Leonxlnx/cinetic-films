"""Match the two photographed moments of the original engraved figure."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT));sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import incipit,edge
from paper import *
import types
cases=[(776.,32.,1.304),(815.,-100.,1.167),(842.,18.,1.146),
       (851.,24.,1.013),(873.,32.,1.078),(845.,-64.,1.23),
       (860.,-138.,1.171),(865.,42.,.968)]
def stand(c,item):
    i,landing=item
    x,y,k=cases[i]
    c.clear(color(PAPER))
    if landing:
        text(c,'I see',86.,222.,218.,BLACK,'Semibold',-.033)
        text(c,'it.',83.,514.,238.,BLACK,'Semibold',-.033)
    else:
        text(c,'Why',86.,199.,251.,BLACK,'Semibold',-.039)
        text(c,'five?',76.,535.,222.,BLACK,'Semibold',-.035)
    xf(c,x,y,k)
    mask=incipit.four()
    for j in range(18,-1,-1):
        col=tint(0x121314,0xADAFB1,(j/18.)**1.4)
        translated(c,mask,j*1.95,j*1.01,paint(col))
    c.drawPath(mask,gradient([(18,380),(786,682)],[0x2B2C2F,0x000001]))
    if not landing or i:incipit.facets(c,1.24,0)
    incipit.ledger(c,1.24)
    if landing:
        text(c,'4',631.,421.,79.,WHITE,'Semibold',-.05,.5,.5)
        text(c,'3',345.,727.,79.,WHITE,'Semibold',-.05,.5,.5)
        xf(c,273.,346.,1.,edge.TURN)
        text(c,'5',0.,0.,.842*120.,WHITE,'Heavy',-.009,.5,.5)
        c.restore()
    else:
        incipit.side(c,1.24);incipit.pointmark(c,1.24)
    c.restore()
