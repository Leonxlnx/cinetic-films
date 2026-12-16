"""Vector Inter from the 5.2 distribution. HarfBuzz positioning is preserved
through the screen composite and in the tiny lens and dial engravings."""
from pathlib import Path
import math, os, sys
from functools import lru_cache
import skia as sk
import uharfbuzz as hb
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parents[1]
BIN=Path(os.environ.get('BLENDER52','C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'))
DATA=BIN.parent/'5.2'/'datafiles'
S=ROOT/'source'

def prepare():
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    for weight in [410,510]:
        dest=S/f'Inter-{weight}.ttf'
        if dest.exists():continue
        f=TTFont(DATA/'fonts'/'Inter.woff2')
        instantiateVariableFont(f,{'opsz':14,'wght':weight},inplace=True)
        f.flavor=None
        f.save(dest)

@lru_cache(maxsize=3)
def face(weight):
    path=S/f'Inter-{weight}.ttf'
    h=hb.Face(path.read_bytes())
    f=hb.Font(h)
    f.scale=(h.upem,h.upem)
    hb.ot_font_set_funcs(f)
    t=sk.Typeface.MakeFromFile(str(path))
    font=sk.Font(t,h.upem)
    font.setHinting(sk.FontHinting.kNone)
    font.setSubpixel(True)
    font.setLinearMetrics(True)
    return f,font,h.upem

@lru_cache(maxsize=512)
def glyph(gid,weight):
    return face(weight)[1].getPath(gid)

@lru_cache(maxsize=2800)
def shape(text,weight=410,spacing=0):
    font,_,upem=face(weight)
    b=hb.Buffer()
    b.add_str(text)
    b.guess_segment_properties()
    hb.shape(font,b,{'kern':True,'liga':True})
    x=0
    allp=sk.Path()
    for gi,gp in zip(b.glyph_infos,b.glyph_positions):
        if not gi.codepoint:raise ValueError('Missing glyph in '+repr(text))
        p=glyph(gi.codepoint,weight)
        if p:allp.addPath(p,x+gp.x_offset,-gp.y_offset)
        x+=gp.x_advance+spacing*upem
    return allp,max(0,x-spacing*upem)/upem,upem

@lru_cache(maxsize=360)
def color(v):
    if type(v) is int:return v
    v=v.lstrip('#')
    if len(v)==3:v=''.join(c*2 for c in v)
    return int(('FF' if len(v)==6 else '')+v,16)
def ink(col):
    return sk.Paint(AntiAlias=True,Color=color(col))
def draw(c,text,x,y,size,fill='FFF',weight=410,align=0,spacing=0,baseline=False):
    if not text:return 0
    p,w,upem=shape(str(text),weight,spacing)
    c.save()
    c.translate(x-w*size*align,y if baseline else y+size*.356)
    c.scale(size/upem,size/upem)
    c.drawPath(p,ink(fill))
    c.restore()
    return w*size
def width(text,size,weight=410,spacing=0):
    return shape(str(text),weight,spacing)[1]*size

def circular(c,txt,x,y,radius,deg,size,spacing=.04,flip=False):
    sign=-1 if flip else 1
    advances=[width(t,size,510)+size*spacing for t in txt]
    theta=math.radians(deg)-.5*sign*(sum(advances)-size*spacing)/radius
    for adv,ch in zip(advances,txt):
        alpha=theta+sign*(adv-size*spacing)*.5/radius
        c.save()
        c.translate(x+math.sin(alpha)*radius,y-math.cos(alpha)*radius)
        c.rotate(math.degrees(alpha)+(180 if flip else 0))
        draw(c,ch,0,0,size,'fff',510,.5)
        c.restore()
        theta+=sign*adv/radius

def atlas():
    out=S/'markings.png'
    surf=sk.Surface(2048,2048)
    c=surf.getCanvas()
    c.clear(sk.ColorBLACK)
    # Lens identification and coating index. The adjacent marks meet the
    # actual circumference and local geometry of the front mounting ring.
    circular(c,'P 2 8',512,512,439,0,47,.043)
    circular(c,'28 mm   F2.8',512,512,438,180,43,.068,True)
    circular(c,'ASPHERICAL',512,512,439,-61,30,.127)
    circular(c,'Ø 34',512,512,439,63,38,.079)
    c.drawCircle(73,512,6.6,ink('fff'))
    c.drawCircle(951,512,6.6,ink('fff'))
    for i,angle in enumerate([20,25,30,35,40]):
        c.save();c.translate(512,512);c.rotate(angle)
        c.drawRoundRect(sk.Rect.MakeXYWH(-1.6,-445,3.2,12),1.6,1.6,ink('bbb'))
        c.restore()
    # Dial. Printed on the moving aluminium button face.
    for i,t in enumerate(['P','A','S','M','C1','C2']):
        angle=-90+i*45
        circular(c,t,1536,512,352,angle,104 if len(t)==1 else 82,.025)
    c.save()
    c.translate(1536,512)
    c.rotate(180)
    c.drawRoundRect(sk.Rect.MakeXYWH(-54,-384,78,61),6,6,ink('fff'))
    p=sk.Path().moveTo(30,-369).lineTo(63,-389).lineTo(63,-319).lineTo(30,-339).close()
    c.drawPath(p,ink('fff'))
    c.restore()
    c.save()
    c.translate(1536,512)
    c.rotate(225)
    c.drawRoundRect(sk.Rect.MakeXYWH(-59,-387,118,69),8,8,ink('fff'))
    c.drawRoundRect(sk.Rect.MakeXYWH(-46,-374,92,43),4,4,ink('000'))
    c.drawRect(sk.Rect.MakeXYWH(-7,-379,14,54),ink('fff'))
    c.restore()
    for i in range(8):
        c.save();c.translate(1536,512);c.rotate(45*i)
        c.drawRoundRect(sk.Rect.MakeXYWH(-6,-471,12,43),4,4,ink('fff'))
        c.restore()
    # Small, intentionally plain model name on the body.
    draw(c,'P28',512,1530,184,'fff',510,.5,.005)
    img=surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
    Image.fromarray(img[:,:,0]).save(out,compress_level=2)
    return out

