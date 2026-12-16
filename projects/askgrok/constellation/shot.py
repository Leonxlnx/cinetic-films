"""Public interface for the Slack reply passage."""
from .space import *
from .reply import flat

def raster_scale(c):
    m=c.getTotalMatrix()
    raw=math.hypot(m.getScaleX(),m.getSkewY())
    return min(1.5,max(.25,float(raw)))

def paint(c,pic):
    q=pic.surface.makeImageSnapshot()
    c.drawImageRect(q,rectangle(0.,0.,1920.,1080.),sk.SamplingOptions(),sk.Paint(BlendMode=sk.BlendMode.kSrc))

def render(c,f):
    f=float(min(STOP,max(START,f)))
    q=raster_scale(c)
    page=Page(rate=q,back=BACK)
    if f<=START:boundary(page,False)
    elif f>=STOP:flat(page)
    else:
        from .depth import draw
        draw(page,f)
    paint(c,page)

def answer(c):
    g=Page(rate=raster_scale(c),back=BACK)
    boundary(g,True)
    paint(c,g)

def editor(c,text='',**kw):
    g=Page(rate=raster_scale(c),back=BACK)
    pos=flat(g,text,**kw)
    paint(c,g)
    return pos
