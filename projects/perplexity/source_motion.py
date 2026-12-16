"""Numerical collision test for the source expansion and the departing word."""
from machine import *
from answer import *
import wetprint as wet,computer as comp
def gap(f,start):
    a=curve(f,488,523,(.38,.03,.18,1.))
    b=curve(f,start,524,(.28,.01,.18,1.))
    scale=mix(C_SIZE,15.62*PANEL_Z,a)
    end=mix(LEFT,PANEL_X,a)+C_WIDTH+.032*scale
    bottom=mix(CLAIM_Y,PANEL_Y,a)+.642*scale
    x=mix(CITE[0],PANEL_X,b)
    y=mix(CITE[1],SOURCE_TOP,b)
    gap_x=x-end
    gap_y=y-bottom
    return float(gap_x),float(gap_y)
def safe(f,start=CLEAR_CLAIM):
    b=curve(f,start,524,(.28,.01,.18,1.))
    x=mix(CITE[0],PANEL_X,b)
    y=mix(CITE[1],SOURCE_TOP,b)
    w=mix(CITE[2],PANEL_W*PANEL_Z,b)
    h=mix(CITE[3],SOURCE_H,b)
    label=curve(f,start,527,(.31,.062,.61,.981))
    xd=mix(CITE[0]+SCALE*18.,PANEL_X+37.*PANEL_Z,label)
    sd=mix(11.2*SCALE,12.76*PANEL_Z,b)
    badge=width(DOMAIN,sd,485)
    shield=(10.4+5.0)*PANEL_Z if b>.63 else 0
    return [xd-x,x+w-xd-badge-shield,PANEL_X+16*PANEL_Z-x,Q_LEFT-x]
def word_gap(f):
    g=comp.panel_shape(f)
    q=wet.composition(f)
    x,y,z,vis=wet.thin_params(f,q)
    e=ink_bounds(wet.FAR,wet.TYPE*z,wet.WT,wet.LS)
    bottom=y+.342*wet.TYPE*z+e[3]
    return [float(vis),float(g.y-bottom),float(g.y-bottom-wet.opening_amount(f)*111.39)]
if __name__=="__main__":
    for start in [488,493,494,495,496,497]:
        values=[(float(f),gap(f,start),safe(f,start)) for f in np.arange(488.,528.,.125)]
        print('at',start,'smallest xy',min((max(g),f) for f,g,m in values),
              'domain',min(min(m[:2]) for f,g,m in values),
              'first intact title',next(f for f,g,m in values if m[2]>5.))
    for f in (488,491,493,494,495,496,497,498,499,500,502,504,506,508,510,512,514,516,518,520,522,524):
        print('f%4d'%f,'old %6.1f %6.1f'%gap(f,488.),'new %6.1f %6.1f'%gap(f,CLEAR_CLAIM),'domain %6.1f %6.1f, title %6.1f, quote %6.1f'%tuple(safe(f)))
    for f in (799,804,806,809,812,814,817,821,824,827):
        v,a,b=word_gap(f)
        print('%4d visible %4.2f word gap %6.1f original %6.1f'%(f,v,a,b))
