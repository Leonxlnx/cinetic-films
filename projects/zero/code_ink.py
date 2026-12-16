"""Body text for the one animated close-up of the actual lotus code."""
from pathlib import Path
import math,sys,re
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
from vector import *

EDITOR=(-51.,0.,1.83)
CODE_X=622.
CODE_Y=259.
STEP=20.
FONT=14.
SPACE=6.8
WIDTH,HEIGHT=2304,1536
ATLAS_SIZE=121.
INK_WEIGHT=500
@cache(1)
def settings():
    source=(P/'site.js').read_text(encoding="utf-8").splitlines()
    begin=next(i for i,s in enumerate(source) if "function openLotus()" in s)
    body=tuple(source[begin:begin+3])
    if not body[-1].strip()=='}':raise ValueError("Check openLotus layout")
    size=ATLAS_SIZE/FONT
    x=WIDTH*.5-advance(body[0].lstrip(),ATLAS_SIZE,INK_WEIGHT,-.018)*.5
    y=HEIGHT*.5-STEP*size
    indent=len(body[0])-len(body[0].lstrip())
    return body,size,x,y,indent

def registration():
    # Build the affine projection from the very same text metrics. The
    # ink can land on the moving tissue without jumping on the contact.
    body,size,x,y,indent=settings()
    left,top,z=EDITOR
    dx=left+z*(CODE_X+SPACE*indent)-x*z/size
    dy=top+z*CODE_Y-y*z/size
    return (dx,dy,WIDTH*z/size,HEIGHT*z/size)

def palette_text(c,body,x,y,size,weight=450,alpha=1.):
    # Syntax and punctuation from the living source, in the same Geist as the film.
    normal=0x2a1325
    hue=0x97246e
    parts=re.split(r'(function\b|return\b|float\b|vec[234]\b|100\b|setValue\b|openLotus\b)',body)
    ink=[hue if x in ('function','float','vec2','vec3','vec4','return') else 0x006947 if x in ('100','setValue','openLotus') else normal for x in parts]
    pos=x
    for part,tone in zip(parts,ink):
        label(c,part,pos,y,size,tone,weight,-.018,0,alpha)
        pos+=advance(part,size,weight,-.018)

def atlas():
    w=WIDTH;h=HEIGHT
    surface=sk.Surface(w,h)
    c=surface.getCanvas();c.clear(0)
    flower=(P/'gl'/'plant.vert').read_text(encoding="utf-8")
    body,size,x,y,indent=settings()
    for k,line in enumerate(body):
        shift=len(line)-len(line.lstrip())-indent
        palette_text(c,line.lstrip(),x+SPACE*shift*size,y+STEP*k*size,ATLAS_SIZE,INK_WEIGHT)
    lines=flower[flower.index("float phase("):flower.index("}",flower.index("float phase("))+1].splitlines()
    caution=[a.strip() for a in lines if a.strip()]
    for k,line in enumerate(caution[:3]):
        palette_text(c,line,w*.281,165.+72.*k,35.,450,.63)
    lines=flower[flower.index("vec3 tepal("):].splitlines()[:4]
    for k,line in enumerate(lines):
        palette_text(c,line.strip(),w*.248,1185.+71.*k,35.,450,.59)
    image=surface.makeImageSnapshot()
    return np.ascontiguousarray(image.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType))

if __name__=="__main__":
    from PIL import Image
    im=atlas()
    Image.fromarray(im).save(P/'review'/'code-ink.png')
