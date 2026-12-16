"""Measure pairs on Mona Sans contours at the small-player size."""
from pathlib import Path
import math,sys,json
from functools import lru_cache
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import uharfbuzz as hb

SETTINGS={
    'hero':((615,100,86),-.012,{'f?':31}),
    'sign':((627,100,88),-.008,{'Co':11,'it':5,'Hu':-9,'ub':-8,'il':-3,'b ':11}),
    'sub':((475,100,38),-.007,{'xt':12}),
    'menu':((435,100,0),0.,{}),
    'head':((590,100,0),-.01,{'xt':14}),
    'code':((465,100,0),0.,{}),
    'legend':((510,100,18),0.,{}),
    'filename':((510,100,18),0.,{}),
}
LABELS=[
    ('Change one thing.','hero',175.),('And the','hero',194.),('other','hero',194.),('half?','hero',194.),
    ('GitHub Copilot','sign',188.),('Next edit suggestions','sub',89.),
    ('Go To / Accept','menu',26.*2.295*1.155),('Copilot Next Edit Suggestion','head',24.*2.295*1.155),
    ('top = fan(6)','code',106.*1.121),('bottom = fan(12)','code',106.*1.045),
    ('12','code',106.*1.045),('23','code',97.*1.045),('pleat.py','filename',45.),
    ('Tab','legend',96.),('Tab','menu',22.*2.295*1.155)]
class Poly(BasePen):
    def __init__(self,glyphs):
        super().__init__(glyphs)
        self.left={};self.right={}
    def _moveTo(self,p):
        self.start=p
        self.last=p
    def _lineTo(self,p):
        a,b=self.last
        self.last=p
        c,d=p
        if d==b:return
        slope=(c-a)/(d-b)
        for y in range(math.ceil(min(b,d)),math.ceil(max(b,d))):
            x=a+(y-b)*slope
            self.left[y]=min(x,self.left.get(y,x))
            self.right[y]=max(x,self.right.get(y,x))
    def _closePath(self):self._lineTo(self.start)
    def _endPath(self):self._closePath()
    def _qCurveToOne(self,c,end):
        start=self.last
        curvature=max(abs(a-2.*b+v) for a,b,v in zip(start,c,end))
        n=max(1,math.ceil(math.sqrt(curvature/.48)))
        for i in range(1,n+1):
            t=i/n;u=1.-t
            self._lineTo(tuple(u*u*a+2.*u*t*b+t*t*v for a,b,v in zip(start,c,end)))
    def _curveToOne(self,p,q,end):
        start=self.last
        for i in range(1,65):
            t=i/64.;u=1.-t
            self._lineTo(tuple(u**3*a+3.*u*t*(u*b+t*c)+t**3*v for a,b,c,v in zip(start,p,q,end)))
@lru_cache(None)
def load(name):
    from letter import instance_path
    file=instance_path(*SETTINGS[name][0])
    face=TTFont(file)
    font=hb.Font(hb.Face(file.read_bytes()))
    assert font.face.upem==face['head'].unitsPerEm==1000
    return face.getGlyphSet(),face.getGlyphOrder(),font
@lru_cache(140)
def glyph(name,index):
    source,order,_=load(name)
    pen=Poly(source)
    source[order[index]].draw(pen)
    return pen.left,pen.right
def pair_stats(label,style,points,device=390):
    glyphs,order,font=load(style)
    _,spacing,fits=SETTINGS[style]
    px=points*.001*device/1920.
    buf=hb.Buffer();buf.add_str(label);buf.guess_segment_properties()
    from letter import features
    hb.shape(font,buf,features(label,SETTINGS[style][0]))
    start=[]
    adv=0.
    for p,g in zip(buf.glyph_positions,buf.glyph_infos):
        pair=label[g.cluster:g.cluster+2]
        x=adv+p.x_offset
        start.append((x,g.codepoint,pair))
        adv+=p.x_advance+spacing*1000+fits.get(pair,0)
    data=[]
    for (x,a,pair),(y,b,_) in zip(start,start[1:]):
        if ' ' in pair:continue
        ends=glyph(style,a)[1];begins=glyph(style,b)[0]
        rows=ends.keys() & begins.keys()
        if not rows:continue
        space=sorted(y-x+begins[k]-ends[k] for k in rows)
        d=space[0];e=space[int(.13*len(space))]
        data.append(dict(pair=pair,bare=round(d,2),percent13=round(e,2),
                         gap_px=round(d*px,3),width13=round(e*px,3),rows=len(rows)))
    return dict(label=label,style=style,size=points,row=round((adv-spacing*1000)*px,3),pairs=data)
def report(device=390,tag='a'):
    rows=[]
    for item in LABELS:
        budget(ROOT)
        r=pair_stats(*item,device)
        print(item[0],r['row'],' '.join(f"{p['pair']} {p['gap_px']:.2f}/{p['width13']:.2f}" for p in r['pairs']),flush=True)
        rows.append(r)
    (ROOT/'research'/('small-type-'+tag+'.json')).write_text(json.dumps(rows,indent=2),'utf8')
    return rows
if __name__=='__main__':report()
