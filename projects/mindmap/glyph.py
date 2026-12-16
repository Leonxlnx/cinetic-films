"""Shape directly from the two OFL sources, no operating-system fallback."""
from space import *
import skia as sk
import uharfbuzz as hb
from functools import lru_cache
import ink as g
@lru_cache(maxsize=2)
def sourceface(flex):
    fn=A/('googlesansflex.ttf' if flex else 'googlesans.ttf')
    tf=sk.Typeface.MakeFromFile(str(fn))
    return tf,hb.Face(fn.read_bytes())
@lru_cache(maxsize=48)
def face(weight=400,width=100,rond=0,opt=None):
    flex = (opt or 0)>18 or width!=100 or rond or weight>700 or weight<400
    tf,hf=sourceface(bool(flex))
    coords=dict(wght=float(weight),opsz=float(opt or (120 if flex else 18)))
    if flex:coords.update(ROND=float(rond),wdth=float(width))
    V=sk.FontArguments.VariationPosition
    pos=V.Coordinates([V.Coordinate(int.from_bytes(k.encode(),'big'),v) for k,v in coords.items()])
    instance=tf.makeClone(sk.FontArguments().setVariationDesignPosition(V(pos)))
    assert instance is not None
    h=hb.Font(hf)
    h.set_variations(coords)
    return h,sk.Font(instance,hf.upem),hf.upem
@lru_cache(maxsize=1600)
def shape(text,weight=400,ls=0,width=100,rond=0,opt=None):
    h,f,m=face(weight,width,rond,opt)
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties()
    hb.shape(h,b,{'kern':True,'liga':True})
    ids=[k.codepoint for k in b.glyph_infos]
    if 0 in ids: raise ValueError(f'No support for glyph(s) in {text!r}')
    paths=f.getPaths(ids)
    x=0;q=sk.Path()
    for path,p in zip(paths,b.glyph_positions):
        if path is not None:q.addPath(path,x+p.x_offset,-p.y_offset)
        x+=p.x_advance+ls*m
    return q,max(0.,x/m-ls),m
def wide(t,z,weight=400,ls=0,**options):
    return shape(t,weight,ls,**options)[1]*z
def label(c,t,x,y,z,color=0x1C1C1F,weight=400,ls=0,align=0,alpha=1.,base=.35,**options):
    if not t or alpha<=.001 or z<=0:return
    q,w,m=shape(t,weight,ls,**options)
    g.xf(c,x,y,z/m);c.translate(-w*m*align,m*base)
    c.drawPath(q,g.paint(color,alpha))
    c.restore()
def plate(caption,weight=890,ls=-.035,width=105,rond=6,w=2848,h=1168,fraction=.9):
    q,l,m=shape(caption,weight,ls,width,rond,144)
    a=q.computeTightBounds();s=min(w*fraction/a.width(),(h-34)/a.height())
    im=sk.Surface(w,h);c=im.getCanvas();c.clear(0xff000000)
    c.translate(w*.5,h*.5);c.scale(s,s);c.translate(-a.centerX(),-a.centerY())
    c.drawPath(q,g.paint(0xffffff))
    return im.makeImageSnapshot().toarray()[:,:,0].copy()
def distance(mask):
    one=(mask>=128).astype('uint8')
    return (cv.distanceTransform(one,2,5)-cv.distanceTransform(1-one,2,5)-one*.5+(1-one)*.5+(mask.astype('float32')/255.-one)).astype('float16')
if __name__=='__main__':
    samples=[]
    for weight,ls,width,rond in [(950,-.048,113,2),(885,-.038,105,14),(825,-.036,93,0),(865,-.048,85,72)]:
        m=plate('yellow',weight,ls,width,rond,750,272)
        samples.append(m)
    cv.imwrite(str(F/'type.png'),np.vstack(samples))

