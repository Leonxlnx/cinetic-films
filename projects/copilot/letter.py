"""One proportional sans, including line numbers and the code itself."""
from device import *
import uharfbuzz as hb
import fontTools,hashlib
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
FONT=SRC/'MonaSansVF[wdth,opsz,wght].ttf'

@lru_cache(None)
def face_id():
    # Bind the materialized face to the original variable font and instancer.
    data=FONT.read_bytes()+str(fontTools.__version__).encode('utf8')
    return hashlib.sha256(data).hexdigest()[:16]

@lru_cache(None)
def instance_path(weight=500,width=100,opsz=40):
    name=TEX/f'mona-{face_id()}-{weight}-{width}-{opsz}.ttf'
    if not name.exists():
        with TTFont(FONT,recalcTimestamp=False) as face:
            instantiateVariableFont(face,{'wdth':width,'wght':weight,'opsz':opsz},inplace=True)
            pending=name.with_suffix('.next')
            face.save(pending)
            os.replace(pending,name)
    return name

@lru_cache(None)
def instance(weight=500,width=100,opsz=40):
    name=instance_path(weight,width,opsz)
    tf=sk.Typeface.MakeFromFile(str(name))
    em=tf.getUnitsPerEm()
    return hb.Font(hb.Face(name.read_bytes())),sk.Font(tf,em),em

def features(words,settings):
    features={'kern':True,'liga':True}
    # Preserve the shortcut's double-storey a when the key is embossed.
    # At this optical size Mona's default switches to the single-storey a.
    if words=='Tab' and settings==LABEL:features['ss05']=True
    return features

@lru_cache(1200)
def shape(words,settings,spacing):
    font,face,em=instance(*settings)
    buf=hb.Buffer();buf.add_str(words);buf.guess_segment_properties()
    hb.shape(font,buf,features(words,settings))
    glyphs=face.getPaths([a.codepoint for a in buf.glyph_infos])
    outline=sk.Path();x=0
    for g,pos,info in zip(glyphs,buf.glyph_positions,buf.glyph_infos):
        if not info.codepoint:raise ValueError(f'No glyph in Mona Sans for {words!r}')
        if g is not None:outline.addPath(g,x+pos.x_offset,-pos.y_offset)
        x+=pos.x_advance+spacing*em
        # The display cut is already tightly kerned. The pair table was
        # measured at 1000 units per em in optics.py.
        pair=words[info.cluster:info.cluster+2]
        if settings==(627,100,88):
            x+=em*.001*{'Co':11,'it':5,'Hu':-9,'ub':-8,'il':-3,'b ':11}.get(pair,0)
        if settings==(615,100,86) and pair=='f?':x+=.031*em
        if settings==(475,100,38) and pair=='xt':x+=.012*em
        if settings==(590,100,0) and pair=='xt':x+=.014*em
    return outline,max(0.,x/em-spacing),em
EDITOR=(465,100,0)
LABEL=(510,100,18)
TAB_SPACE=0.
MENU=(435,100,0)
HEADER=(590,100,0)
TITLE=(615,100,86)
def width(words,z,settings=EDITOR,ls=0.):
    return shape(words,settings,ls)[1]*z if words else 0
def text(c,words,x,y,z,color=0xFFFFFF,settings=EDITOR,ls=0.,align=0.,alpha=1.,angle=0.,base=.35):
    q,w,m=shape(words,settings,ls)
    if alpha>0. and z>.002:
        xf(c,x,y,z/m,angle)
        c.translate(-m*w*align,m*base)
        c.drawPath(q,paint(color,alpha))
        c.restore()
    return x+w*z
