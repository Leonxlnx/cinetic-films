from inputs import *
import ink as g
import skia as sk
import numpy as np
from math import *
from functools import lru_cache
from PIL import Image
TITLE="First screening"
CLAUSES=(
    "Okay, so after a fair bit of back and forth, our first screening is this ",
    "To give everyone time to settle in, we’ll start the film at ",
    "And in case anyone missed the room change, it’s in ",
)
DETAILS=("Friday","5 PM","Studio B")
HEADS=tuple(w.replace(" "," \u2009")+"."for w in DETAILS)
HEAD_LS=-.018
NOTE=' '.join(clue+entry+'.'for clue,entry in zip(CLAUSES,DETAILS))
def optical(label,k,ls,gap):
    font,f,m=g.face(k)
    buf=g.hb.Buffer();buf.add_str(label);buf.guess_segment_properties()
    g.hb.shape(font,buf,{'kern':True,'liga':True})
    glyphs=f.getPaths([a.codepoint for a in buf.glyph_infos])
    path=sk.Path()
    x=0.
    for q,pos,info in zip(glyphs,buf.glyph_positions,buf.glyph_infos):
        x+=m*gap.get(info.cluster,.0)
        if q is not None:path.addPath(q,x+pos.x_offset,-pos.y_offset)
        x+=pos.x_advance+ls*m
    return path,max(.0,x/m-ls),m
def signature_offset(label,k,ls):
    # Keep one more sliver of paper between round stems at phone size.
    if k=='Semibold' and label=='Tools' and ls==-.034:
        return optical(label,k,ls,{2:.013})
    if k=='Semibold' and label=='Apple Intelligence' and ls==-.023:
        return optical(label,k,ls+.002,{1:.009,17:.0072})
    return None

def labelshape(label,k='Semibold',ls=HEAD_LS):
    fitted=signature_offset(label,k,ls)
    if fitted is not None:return fitted
    if label=='Okay, so'and k=='Semibold':
        # The relief closes up pairs at the left of the y and o.
        return optical(label,k,ls,{2:.014,3:.018,7:.026})
    if label not in HEADS:return g.shape(label,k,ls)
    # Optical clearances at the P bowl and the period following M or B.
    if label==HEADS[1]:
        a,x,m=g.shape(label[:-2],k,ls)
        b,y,_=g.shape('M',k,ls)
        c,d,_=g.shape('.',k,ls)
        p=sk.Path()
        p.addPath(a,0.,0.)
        x+=.027
        p.addPath(b,x*m,0.)
        x+=y+.041
        p.addPath(c,x*m,0.)
        return p,x+d,m
    if label==HEADS[2]:
        a,x,m=g.shape(label[:-1],k,ls)
        c,d,_=g.shape('.',k,ls)
        p=sk.Path()
        p.addPath(a,0.,0.)
        x+=.012
        p.addPath(c,x*m,0.)
        return p,x+d,m
    return g.shape(label,k,ls)
def labelmask(label,k='Semibold',ls=HEAD_LS):
    path,w,m=labelshape(label,k,ls)
    return path,w,m
def inklabel(c,label,x,y,z,k,ls,wide=1.):
    path,w,m=labelshape(label,k,ls)
    g.xf(c,x,y,z*wide/m,sy=z/m)
    c.translate(0,m*.302)
    c.drawPath(path,g.paint(g.W))
    c.restore()
def alpha(label,k='Text',ls=-.013,em=242,h=1.42):
    pad=4
    length=labelshape(label,k,ls)[1]
    w=ceil(length*em+pad*2)
    height=int(h*em)
    s=sk.Surface(w,height)
    c=s.getCanvas();c.clear(0)
    inklabel(c,label,pad,height/2,em,k,ls)
    return np.ascontiguousarray(s.toarray()[:,:,3]),length
def show(path,a):
    Image.fromarray(a).save(path)
    print(path,flush=True)
if __name__=='__main__':
    print(NOTE)
    for i,c in enumerate(CLAUSES):
        arr,size=alpha(c)
        print(i,arr.shape,size,g.width(DETAILS[i],1,"Semibold",-.048))

