from paths import *
import skia as sk
from functools import lru_cache
import ink as g
from ink import txt,rr,disk,path,line,clip,box,xf,paint,rect,color,tint,width,frame,layer,pointer
# Jost lives in this film's local assets. Shared Inter instances remain read-only.
_original=g.face
@lru_cache(None)
def filmface(name):
    if not name.startswith('Jost'):return _original(name)
    src=A/(name+'.ttf');tf=sk.Typeface.MakeFromFile(str(src));em=tf.getUnitsPerEm()
    return g.hb.Font(g.hb.Face(src.read_bytes())),sk.Font(tf,em),em
g.face=filmface
RAW=0xFFBD00
GOLD=0xFFBD00
PAPER=0xF5F2E9
BLACK=0x101010

def title(c,s,x,y,z,i=PAPER,k='Jost620',ls=-.03,align=.5,o=1.):
    txt(c,s,x,y,z,i,k,ls,align,o,base=.337)
@lru_cache(None)
def mark_art():
    # Exact official inline vector from the navigation in the release notes.
    raw=(ROOT/'refs'/'mark.svg').read_text(encoding='utf8')
    raw=raw.replace('currentColor','#ffffff')
    return sk.SVGDOM.MakeFromStream(sk.MemoryStream(raw.encode()))
def mark(c,x,y,width,ink=PAPER,o=1.):
    xf(c,x-width*.5,y-width*.5*21/45.,width/45.)
    # Same 45 by 21 unit path as the SVG, parsed to allow coloring per scene.
    c.saveLayerAlpha(None,round(255*clip(o)))
    mark_art().render(c)
    p=paint(ink);p.setBlendMode(sk.BlendMode.kSrcIn)
    c.drawRect(rect(0,0,45,21),p)
    c.restore()
    c.restore()

