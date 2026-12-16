"""Editorial lettering, vector marks, inks and paper for How High?"""
from studio import *
from fontTools.svgLib.path import parse_path
import json,csv,re
from datetime import date
PAPER=0xf9f8f2; WARM=0xf4f1e7; WHITEP=0xfffef9; BUBBLE=0xefece5
INK=0x242623; CHAR=0x41433c; ASH=0x696b63; FAINT=0xbeb9ac
BURNT=0xb94f2f; LAVA=0xd85b31; CORAL=0xd97757; MANDARIN=0xeb7b48
CHARCOAL=0x132331
EARTH=0x242625
WATER=0x2d5157
FLAX=0xe9e5d8
BARE=0xfffdf5
def lerpk(x,y,t):
 t=unit(t)
 return sum(round(lerp((x>>n)&255,(y>>n)&255,t))<<n for n in (16,8,0))
class Outline:
 def __init__(self):self.p=sk.Path()
 def moveTo(self,pt):self.p.moveTo(*pt)
 def lineTo(self,pt):self.p.lineTo(*pt)
 def curveTo(self,*pts):self.p.cubicTo(*sum(pts,()))
 def qCurveTo(self,*pts):self.p.quadTo(*sum(pts,()))
 def closePath(self):self.p.close()
 def endPath(self):pass
@memo(256)
def pathdata(d):
 pen=Outline();parse_path(d,pen)
 return pen.p
def fmt(path):
 r=path.computeTightBounds();return (r.left(),r.top(),r.right(),r.bottom())
def symbol_path():
 # Keep the first-party path, including every control point.
 art=(R/'ref/claude.svg').read_text('utf-8-sig')
 assert 'fill="#D97757"' in art
 return pathdata(re.search(' d="([^"]+)"',art)[1])
MASK_ONE=(
 ('M2 91 C24 83 36 62 45 45 Q46 42 50 42 L61 42 C55 68 34 88 8 96 Q2 98 2 91 Z',INK),
 ('M16 103 C42 94 58 76 63 58 C68 76 84 94 110 103 Q103 107 96 107 H30 Q23 107 16 103 Z',INK),
 ('M124 91 C102 83 90 62 81 45 Q80 42 76 42 L65 42 C71 68 92 88 118 96 Q124 98 124 91 Z',INK),
 ('M49 18 C49 -1 77 -1 77 18 C77 37 49 37 49 18 Z',LAVA))
MASK_TWO=(
 ('M7 111 C1 111 0 105 3 102 C20 87 36 59 42 44 Q44 39 48 39 H58 C54 66 40 95 36 111 Z',INK),
 ('M119 111 C125 111 126 105 123 102 C106 87 90 59 84 44 Q82 39 78 39 H68 C72 66 86 95 90 111 Z',INK),
 ('M46 111 Q62 75 63 68 Q64 75 80 111 Z',LAVA),
 ('M49 17 C49 -2 77 -2 77 17 C77 36 49 36 49 17 Z',LAVA))
MASK_THREE=(
 ('M5 95 C21 90 33 73 38 66 Q40 64 44 64 H53 C46 86 25 104 5 103 A4 4 0 0 1 5 95 Z',INK),
 ('M121 95 C105 90 93 73 88 66 Q86 64 82 64 H73 C80 86 101 104 121 103 A4 4 0 0 0 121 95 Z',INK),
 ('M28 115 C47 107 59 95 63 76 C67 95 79 107 98 115 H28 Z',INK),
 ('M52 48 C57 34 68 35 68 23 C68 13 54 11 47 20 L36 11 C45 -3 77 -5 83 14 C90 35 70 40 67 48 Z',LAVA),
 ('M52 62 C52 51 68 51 68 62 C68 73 52 73 52 62 Z',LAVA))
@memo(4)
def artwork(ver=0):
 if ver==0:paths=[(symbol_path(),CORAL)]
 else:paths=[(pathdata(d),col) for d,col in (MASK_ONE,MASK_TWO,MASK_THREE)[ver-1]]
 bb=list(zip(*(fmt(p) for p,col in paths)))
 b=(min(bb[0]),min(bb[1]),max(bb[2]),max(bb[3]))
 return paths,b
def mark(c,x=960,y=540,size=168,ver=0,a=1):
 if a<=0:return
 paths,(l,t,r,b)=artwork(ver)
 s=size/(r-l)
 c.save();c.translate(x,y);c.scale(s,s);c.translate(-.5*(l+r),-.5*(t+b))
 for p,k in paths:c.drawPath(p,ink(k,a))
 c.restore()
# Numeral and text design. These two source files remain unmodified.
FAMILY='Figtree'
@memo(12)
def typeface(family,weight):
 src=R/'ref'/(family+'.ttf')
 f=sk.Typeface.MakeFromFile(str(src));assert f
 v=sk.FontArguments.VariationPosition
 co=v.Coordinates([v.Coordinate(int.from_bytes(b'wght','big'),weight)])
 pos=v(co);a=sk.FontArguments()
 a.setVariationDesignPosition(pos)
 face=f.makeClone(a)
 h=hb.Font(hb.Face(src.read_bytes()))
 h.scale=(4096,4096);hb.ot_font_set_funcs(h)
 h.set_variations({'wght':weight})
 return face,h
@memo(128)
def pen(sz,wt,family):
 tf,h=typeface(family,wt)
 font=sk.Font(tf,sz)
 font.setEdging(sk.Font.Edging.kAntiAlias);font.setHinting(sk.FontHinting.kNone)
 font.setSubpixel(True);font.setLinearMetrics(True)
 return font,h
@memo(3600)
def lettering(s,z=62,wt=450,tr=0,family=FAMILY,num=False):
 assert s
 f,h=pen(z,wt,family)
 b=hb.Buffer();b.add_str(s);b.guess_segment_properties()
 hb.shape(h,b,{'kern':True,'tnum':num})
 x=0.;ids=[];xs=[];ext=[];k=float(z)/4096
 for g,p in zip(b.glyph_infos,b.glyph_positions):
  if not g.codepoint:raise ValueError(('missing glyph',s,family))
  gext=h.get_glyph_extents(g.codepoint)
  x0=x+p.x_offset*k
  if gext and gext.width!=0:
   ext.append([x0+gext.x_bearing*k,-gext.y_bearing*k,x0+(gext.x_bearing+gext.width)*k,-(gext.y_bearing+gext.height)*k])
  xs.append(x0);ids.append(g.codepoint)
  x+=p.x_advance*k+tr
  if s[g.cluster:g.cluster+2]=='Kī':x+=z*.076
 builder=sk.TextBlobBuilder()
 builder.allocRunPosH(f,ids,xs,0)
 if ext:
  bounds=(min(a[0] for a in ext),min(a[1] for a in ext),max(a[2] for a in ext),max(a[3] for a in ext))
 else:bounds=(0.,0.,x-tr,0.)
 return builder.make(),bounds,x-tr
def tw(s,z=62,wt=450,tr=0,family=FAMILY,num=False):
 if not s:return 0
 return lettering(s,z,wt,tr,family,num)[2]
def laid(s,x,y,z=62,wt=450,tr=0,align=.5,base=False,family=FAMILY,num=False):
 b,(l,t,r,d),adv=lettering(s,z,wt,tr,family,num)
 ox=x-l-(r-l)*align;oy=y if base else y-(t+d)/2
 return b,ox,oy,(ox+l,oy+t,ox+r,oy+d),adv
def label(c,s,x=960,y=540,z=62,k=INK,wt=450,tr=0,align=.5,a=1,base=False,family=FAMILY,num=False):
 if not s or a<=0:return
 b,ox,oy,bounds,adv=laid(s,x,y,z,wt,tr,align,base,family,num)
 c.drawTextBlob(b,ox,oy,ink(k,a))
 return bounds
def dots(c,x=960,y=540,d=1,col=ASH):
 for i in [-1,0,1]:ring(c,x+i*9*d,y,1.9*d,col)
@memo(1)
def episodes():
 with (R/'Kilauea-2025.csv').open(encoding='utf-8') as fp:
  rows=[(int(i),date.fromisoformat(d),date.fromisoformat(e),int(m)) for i,d,e,m in list(csv.reader(fp))[1:]]
 assert len(rows)==36 and rows[31][3]==479
 return rows
def paper(c,k=PAPER):c.clear(color(k))
def specimen():
 s,c,im=canvas(k=PAPER)
 for i,fam in enumerate(['Figtree','HankenGrotesk']):
  x=480+i*960
  label(c,fam,x,106,27,BURNT,480,0,family=fam)
  for j,(s1,wt) in enumerate([('How high?',430),('Kīlauea',490),('Episode 35  ·  479 m',415),('Show me the scale.',470)]):
   label(c,s1,x,218+j*110,72,INK,wt,-1.2,family=fam)
  label(c,'0 1 2 3 4 5 6 7 8 9',x,658,44,INK,430,0,family=fam,num=True)
 line(c,150,730,1770,730,FAINT)
 for j in range(4):mark(c,360+j*400,895,154,j)
 print('Logo bounds',artwork(0)[1]);store('lettering.jpg',im,98)
if __name__=='__main__':specimen()

