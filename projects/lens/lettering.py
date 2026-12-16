"""Path-based Google Sans and Japanese lettering shared by UI and fixtures."""
from light import *
import skia as sk
import uharfbuzz as hb
from ink import xf,paint,rect,rr,disk,line,path,blit,W,K
@cache
def typeface(jp,weight,grade):
    p=D/'type'/('delagothicone.ttf' if jp else 'googlesans.ttf')
    tf=sk.Typeface.MakeFromFile(str(p))
    face=hb.Font(hb.Face(p.read_bytes()))
    if not jp:
        axes={'wght':weight,'opsz':18,'GRAD':grade}
        pos=sk.FontArguments.VariationPosition
        coords=pos.Coordinates([pos.Coordinate(int.from_bytes(key.encode('ascii'),'big'),value) for key,value in axes.items()])
        args=sk.FontArguments().setVariationDesignPosition(pos(coords))
        tf=tf.makeClone(args)
        face.set_variations(axes)
    em=tf.getUnitsPerEm()
    return face,sk.Font(tf,em),em
@functools.lru_cache(maxsize=256)
def shaped(text,weight=500,tracking=-.017,jp=False,grade=0):
    face,font,em=typeface(jp,weight,grade)
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
    hb.shape(face,b,{'kern':True,'liga':True})
    ids=[g.codepoint for g in b.glyph_infos]
    if 0 in ids:raise ValueError('Missing glyph in '+text)
    out=sk.Path();x=0.
    for p,q in zip(font.getPaths(ids),b.glyph_positions):
        if p is not None:out.addPath(p,x+q.x_offset,-q.y_offset)
        x+=q.x_advance+tracking*em
    return out,em,(x/em)-tracking
def width(text,size,weight=500,tracking=-.017,jp=False,grade=0):
    return shaped(text,weight,tracking,jp,grade)[2]*size
def type_on(c,text,x,y,size,weight=500,color=K,track=-.018,alpha=1.,align=.5,grade=0,jp=False,baseline=False,slant=0.,scale=1.,stroke=0.):
    if alpha<.001:return
    q,em,advance=shaped(text,weight,track,jp,grade)
    bbox=q.computeTightBounds()
    c.save()
    c.translate(x,y)
    c.scale(size/em*scale,size/em)
    c.skew(slant,0.)
    c.translate(-advance*em*align,0. if baseline else -bbox.centerY())
    c.drawPath(q,paint(color,alpha,stroke*em/size))
    c.restore()
def sheet(w,h,n=1.):
    page=sk.Surface(round(w*n),round(h*n))
    c=page.getCanvas()
    c.clear(0);c.scale(n,n)
    return page,c
def pixels(page):
    return page.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
def inked(page):
    return np.ascontiguousarray(pixels(page)[:,:,3:4])

