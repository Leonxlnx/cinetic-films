"""Make a real extruded numeral from the exact code face.

The two outside edges of 1 lie on the two ruled edges of the leading fold.
The changes in silhouette become cross sections of an extruded print. Every
section uses the same 72-step longitudinal tesselation as the paper.
"""
from pathlib import Path
import math,sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from fontTools.ttLib import TTFont
from fontTools.pens.basePen import BasePen
import uharfbuzz as hb
from functools import lru_cache

# HarfBuzz adds a fourteen-unit origin adjustment before the proportional 1.
X0,X1,Y0,Y1=60.744,72.192,31.220,108.600
LABEL='12'
EPS=1.e-7
class Outline(BasePen):
    def __init__(self,glyphs,x,y,scale):
        super().__init__(glyphs)
        self.x=x;self.y=y;self.scale=scale
        self.contours=[]
    def _moveTo(self,p):
        self.contours.append([])
        self._lineTo(p)
    def _lineTo(self,p):
        self.last=p
        point=(self.x+p[0]*self.scale,self.y-p[1]*self.scale)
        curve=self.contours[-1]
        if curve and math.dist(curve[-1],point)<EPS:return
        curve.append(point)
    def _closePath(self):
        points=self.contours[-1]
        if math.dist(points[-1],points[0])<EPS:points.pop()
    def _endPath(self):self._closePath()
    def _qCurveToOne(self,c,end):
        start=self.last
        curvature=max(abs(a-2.*b+v)*self.scale for a,b,v in zip(start,c,end))
        n=max(1,math.ceil(math.sqrt(curvature/.042)))
        for i in range(1,n+1):
            t=i/n;u=1.-t
            self._lineTo(tuple(u*u*a+2.*u*t*b+t*t*v for a,b,v in zip(start,c,end)))
    def _curveToOne(self,p,q,end):
        start=self.last
        for i in range(1,65):
            t=i/64.;u=1.-t
            self._lineTo(tuple(u**3*a+3.*u*t*(u*b+t*c)+t**3*v for a,b,c,v in zip(start,p,q,end)))
def subtract(p,q):return p[0]-q[0],p[1]-q[1]
def cross(p,q):return p[0]*q[1]-p[1]*q[0]
def cycle(vertices):return zip(vertices,vertices[1:]+vertices[:1])
def area(vertices):return .5*sum(cross(a,b) for a,b in cycle(vertices))
def crossing(p,q,a,b):
    v=subtract(q,p);w=subtract(b,a)
    d=cross(v,w)
    if abs(d)<EPS:return
    top=subtract(a,p)
    t=cross(top,w)/d
    u=cross(top,v)/d
    if EPS<t<1.-EPS and EPS<u<1.-EPS:return p[0]+t*v[0],p[1]+t*v[1]
def outside(vertices):
    # The curved shoulder of this 2 terminates slightly inside the baseline.
    # A font fills that overlap twice. Give it only one physical sidewall.
    for j,(p,q) in enumerate(cycle(vertices)):
        for k,(a,b) in enumerate(cycle(vertices)):
            if k<=j+1:continue
            at=crossing(p,q,a,b)
            if at is None:continue
            one=vertices[:j+1]+[at]+vertices[k+1:]
            two=[at]+vertices[j+1:k+1]
            if area(one)*area(two)<0.:
                raise ValueError('This outline needs a hole.')
            return outside(max((one,two),key=lambda path:abs(area(path))))
    if area(vertices)<0.:return list(reversed(vertices))
    return vertices
def outlines(file):
    face=TTFont(file)
    font=hb.Font(hb.Face(file.read_bytes()))
    scale=106./face['head'].unitsPerEm
    buf=hb.Buffer();buf.add_str(LABEL);buf.guess_segment_properties()
    hb.shape(font,buf,{'kern':True,'liga':True})
    glyphs=face.getGlyphSet()
    x=90.-sum(p.x_advance for p in buf.glyph_positions)*.5*scale
    result=[]
    for p,g in zip(buf.glyph_positions,buf.glyph_infos):
        pen=Outline(glyphs,x+p.x_offset*scale,71.5+.35*106.-p.y_offset*scale,scale)
        glyphs[face.getGlyphName(g.codepoint)].draw(pen)
        assert len(pen.contours)==1
        result.append(outside(pen.contours[0]))
        x+=p.x_advance*scale
    assert min(math.dist((X0,Y1),p) for p in result[0])<1.e-5,(result[0][:4],result[0][-5:])
    assert min(math.dist((X1,Y0),p) for p in result[0])<1.e-5
    return result
def axis(path):
    # Align heights with both the font vertices and the film's physical grid.
    cuts=[y for _,y in path]
    for (x,y),(u,v) in cycle(path):
        if (x-X0)*(u-X0)<0.:cuts.append(y+(v-y)*(X0-x)/(u-x))
    lo,hi=min(cuts),max(cuts)
    for i in range(73):
        level=Y0+(Y1-Y0)*i/72.
        if lo<=level<=hi:cuts.append(level)
    return sorted({round(y,7) for y in cuts})
def intersections(vertices,y):
    # Return each active line with x at the top and bottom of the interval.
    out=[]
    for (x,a),(u,b) in cycle(vertices):
        if abs(b-a)<EPS or not min(a,b)<y<max(a,b):continue
        slope=(u-x)/(b-a)
        out.append((x+(y-a)*slope,slope))
    assert len(out)%2==0
    return sorted(out)
def facets(path,levels,numeral):
    for y,v in zip(levels,levels[1:]):
        if v-y<EPS:continue
        middle=(y+v)*.5
        h=(v-y)*.5
        points=intersections(path,middle)
        for (x,s),(u,t) in zip(points[::2],points[1::2]):
            full=(x-h*s,u-h*t,x+h*s,u+h*t)
            for part in ((-1,0) if numeral==1 else (1,)):
                if part==0:coords=[max(X0,a) for a in full]
                elif part==-1:coords=[min(X0,a) for a in full]
                else:coords=full
                a,b,c,d=coords
                reach=max(b-a,d-c)
                if reach<EPS:continue
                n=max(1,math.ceil(reach/6.))
                for i in range(n):
                    left=i/n;right=(i+1)/n
                    yield part,[(a+(b-a)*left,y),(a+(b-a)*right,y),
                                (c+(d-c)*right,v),(c+(d-c)*left,v)]
def extra(vertices,levels):
    refined=[]
    for (x,y),(a,b) in cycle(vertices):
        refined.append((x,y))
        if abs(b-y)<EPS:continue
        between=[v for v in levels if min(b,y)+EPS<v<max(b,y)-EPS]
        if b<y:between.reverse()
        for v in between:refined.append((x+(v-y)*(a-x)/(b-y),v))
    return refined
def miters(path):
    normals=[]
    for a,b in cycle(path):
        x,y=subtract(b,a)
        length=math.hypot(x,y)
        assert length>EPS
        normals.append((y/length,-x/length))
    out=[]
    for i,(x,y) in enumerate(normals):
        a,b=normals[i-1]
        dot=x*a+y*b
        length=max(.48,1.+dot)
        out.append(((x+a)/length,(y+b)/length))
    return out
def corners():
    # Width, thickness fraction, and depth reserved for the rolled edge.
    for i in range(5):
        a=i*math.pi/8.
        yield math.sin(a),0.,1.-math.cos(a)
    for i in reversed(range(5)):
        a=i*math.pi/8.
        yield math.sin(a),1.,math.cos(a)-1.

@lru_cache(1)
def build(file):
    vertices=[]
    triangles=[]
    def quad(data):
        j=len(vertices)
        vertices.extend(data)
        triangles.extend((j,j+1,j+2,j+2,j+3,j))
    summary=[]
    for numeral,path in enumerate(outlines(file),1):
        budget(ROOT)
        levels=axis(path)
        total=0.
        for part,patch in facets(path,levels,numeral):
            total+=area(patch)
            for rear in (0.,1.):
                quad([(x,y,part,3*rear,0.,0.,rear,0.) for x,y in patch])
        assert abs(area(path)-total)<.0001,(area(path),total)
        border=extra(path,levels)
        norm=miters(border)
        rings=list(corners())
        for j,(a,b) in enumerate(cycle(border)):
            part=1 if numeral==2 else (0 if (a[0]+b[0])*.5>=X0-EPS else -1)
            p=norm[j];q=norm[(j+1)%len(norm)]
            for u,v in zip(rings,rings[1:]):
                label=2 if u[1]!=v[1] else 1
                def point(x,n,ring):
                    d,g,h=ring
                    return (*x,part,label,d*n[0],d*n[1],g,h)
                quad([point(a,p,u),point(b,q,u),point(b,q,v),point(a,p,v)])
        summary.append(dict(numeral=numeral,area=round(total,4),sections=len(levels)-1,contour=len(border)))
    return vertices,triangles,summary
if __name__=='__main__':
    from letter import EDITOR,instance_path
    rows,indices,info=build(instance_path(*EDITOR))
    print(info,len(indices)//3,'triangles')
