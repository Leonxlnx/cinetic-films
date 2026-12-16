"""Hand-shaped headline masters and Adobe's open type families.

Glyphs are converted to signed distance fields. This lets a thin edge and
the main design travel on a surface and remain sharp at macro scale.
"""
from device import *
import skia as sk
import uharfbuzz as hb
FAMILIES={'italic':'SourceSerif4Display-It','it':'SourceSerif4-It','bold':'SourceSans3-Black','text':'SourceSans3-Regular','semi':'SourceSans3-Semibold'}
@lru_cache(None)
def character(k):
    path=SRC/(FAMILIES[k]+'.otf')
    tf=sk.Typeface.MakeFromFile(str(path))
    if not tf:raise ValueError(path)
    em=tf.getUnitsPerEm()
    return hb.Font(hb.Face(path.read_bytes())),sk.Font(tf,em),em
@lru_cache(1400)
def shape(s,k,ls):
    font,f,m=character(k)
    buf=hb.Buffer();buf.add_str(s);buf.guess_segment_properties()
    hb.shape(font,buf,{'kern':True,'liga':True})
    glyphs=f.getPaths([a.codepoint for a in buf.glyph_infos])
    outline=sk.Path();x=0
    for g,pos in zip(glyphs,buf.glyph_positions):
        if g is not None:outline.addPath(g,x+pos.x_offset,-pos.y_offset)
        x+=pos.x_advance+ls*m
    return outline,max(0.,x/m-ls),m
def outline(seq):
    p=sk.Path().moveTo(*seq[0])
    for q in seq[1:]:
        if len(q)==2:p.lineTo(*q)
        elif len(q)==4:p.quadTo(*q)
        else:p.cubicTo(*q)
    p.close()
    return p
# A broad lower bowl, tangent terminals and tight compressed diagonal.
# The deep fork in the Y keeps the upper snow ridge in view.
S=[(173,72),(123,72),(122,51,111,41,90,41),(69,41,57,51,57,65),
    (57,79,67,86,86,91),(111,98),(157,110,178,132,178,168),
    (178,213,143,242,88,242),(31,242,0,214,0,165),(51,165),
    (52,189,65,200,89,200),(111,200,125,190,125,175),
    (125,161,116,153,95,147),(69,140),(26,129,4,107,4,71),
    (4,28,40,0,92,0),(141,0,172,26,173,72)]
K=[(0,4),(51,4),(51,104),(54,104),(121,4),(181,4),(106,110),
   (184,238),(123,238),(72,149),(51,177),(51,238),(0,238)]
Y=[(0,4),(59,4),(98,99),(101,99),(139,4),(197,4),
   (125,149),(125,238),(73,238),(73,149)]
def mask(path,w,h,pad=14):
    b=path.computeTightBounds()
    canvas=sk.Surface(w+pad*2,h+pad*2)
    c=canvas.getCanvas();c.clear(0);c.translate(pad,pad)
    c.scale(w/b.width(),h/b.height());c.translate(-b.left(),-b.top())
    c.drawPath(path,sk.Paint(Color=0xffffffff,AntiAlias=True))
    a=canvas.makeImageSnapshot().toarray()[:,:,3]
    binary=np.ascontiguousarray(a>127,dtype='u1')
    d=cv.distanceTransform(binary,cv.DIST_L2,5)-cv.distanceTransform(1-binary,cv.DIST_L2,5)
    d=np.sign(d)*(np.abs(d)-.5)
    d[(a>0)&(a<255)]=(a[(a>0)&(a<255)].astype('f4')-127.5)/255.
    return np.ascontiguousarray(d,dtype='f2')
def make():
    samples=[]
    for shape_ in [S,K,Y]:
        path=outline(shape_)
        samples.append(mask(path,748,956,pad=34))
    np.save(TEX/'sky-type.npy',np.vstack(samples))
    for name,s,k,ls,h in [('lead','Just the','italic',-.042,300),('take','Take the','italic',-.036,300),('back','light back.','italic',-.034,300)]:
        path=shape(s,k,ls)[0]
        b=path.computeTightBounds()
        w=round(h*b.width()/b.height())
        np.save(TEX/(name+'.npy'),mask(path,w,h,pad=16))
if __name__=='__main__':make()
