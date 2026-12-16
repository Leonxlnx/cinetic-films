"""Optical checks on the edges of the opened numeral."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import edge,film
from edge import *

@lru_cache(None)
def cut():
    return polygon([(0.,560.),(420.,.0),(645.,.0),(29.25,821.),(.0,821.)])
def direct(c,u0,v0,u1,v1,sx,sy):
    # The entire visible diagonal is at v=90. Draw that edge once with
    # the exact same facets and tone as the original engraved face.
    xf(c,CNT_X+sx,CNT_Y+sy,SHAPE_K,TURN)
    c.clipRect(rect(u0,v0,u1-u0,240.),doAntiAlias=True)
    c.rotate(-TURN);c.translate(-FIVE_ORIGIN[0],-FIVE_ORIGIN[1])
    q=cut()
    c.drawPath(q,gradient([(18,380),(786,682)],[0x2B2C2F,0x000001]))
    facets(c,LAST_FACE,mask=q)
    c.restore()
def render(c,t,variant):
    fn=edge.offcut
    if variant in (1,2,3):
        y=[0.,90.,90.56,89.945][variant]
        edge.offcut=lambda c,u0,v0,u1,v1,sx,sy:fn(c,u0,v0,u1,y,sx,sy)
    if variant==4:edge.offcut=direct
    try:film.draw(c,t)
    finally:edge.offcut=fn
def picture(t,variant,cx=1184.,cy=611.,w=250,h=173,scale=1.):
    guard.budget(PROJECT)
    s=sk.Surface(w,h)
    c=s.getCanvas()
    c.translate(w*.5,h*.5)
    c.scale(scale,scale)
    c.translate(-cx,-cy)
    render(c,t,variant)
    return pixels(s)
def matrix():
    guide=[]
    selected=[(1125.,620.),(912.,910.),(1295.,231.),(1561.,56.)]
    for v in [0,1,2,3,4]:
        row=[]
        errors=[]
        for x,y in selected:
            a=picture(36.461999,v,x,y)
            b=picture(36.462001,v,x,y)
            d=cv.absdiff(a,b).max(axis=2)
            errors.append((round(d.mean(),4).item(),int(d.max()),int((d>45).sum())))
            row.append(b)
        print(v,errors)
        guide.append(np.hstack(row))
    encode(S/'diagonal-a.png',np.vstack(guide))
    rows=[]
    for v in [0,1,4]:
        series=[]
        for f in [2188,2189,2194,2197]:
            t=f/60.
            x=1125.;y=620.
            if f>=2194:x,y=916.,905.
            pic=picture(t,v,x,y,318,229,1.66)
            series.append(pic)
        rows.append(np.hstack(series))
    encode(S/'diagonal-b.png',np.vstack(rows))
if __name__=='__main__':matrix()
