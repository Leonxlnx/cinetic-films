"""Set type with exact ink bounds and prepare original vector marks in one mask atlas."""
from mathcut import *
import numpy as np
from PIL import Image,ImageFont,ImageDraw

GX,GY=8192,4096
GUTTER=17
@dataclass(frozen=True)
class Sprite:
    rect:tuple
    source:float
    left:float=0.
    top:float=0.
    advance:float=0.

    def metrics(self,size):
        q=size/self.source
        return (self.rect[2]*q,self.rect[3]*q,self.left*q,self.top*q,self.advance*q)

def svg_mask(name,extent):
    import skia
    data=(ROOT/'web'/name).read_bytes()
    doc=skia.SVGDOM.MakeFromStream(skia.MemoryStream.MakeCopy(data))
    surf=skia.Surface(extent,extent)
    canvas=surf.getCanvas()
    canvas.clear(skia.ColorTRANSPARENT)
    box=doc.containerSize()
    canvas.scale(extent/box.width(),extent/box.height())
    doc.render(canvas)
    tex=surf.makeImageSnapshot().toarray()
    return Image.fromarray(tex[:,:,3].copy())

POINTERS={
    'pointer':[(11,4),(54,38),(34,39),(44,55),(34,60),(24,43),(11,55)],
    'scrub':[(3,32),(14,20),(14,28),(50,28),(50,20),(61,32),(50,44),(50,36),(14,36),(14,44)]
}

def silhouette(name,extent):
    import skia
    shape=name.split('_')[0]
    border=name.endswith('_border')
    surf=skia.Surface(extent,extent)
    canvas=surf.getCanvas()
    canvas.clear(skia.ColorTRANSPARENT)
    canvas.scale(extent/64.,extent/64.)
    pts=POINTERS[shape]
    path=skia.Path()
    path.moveTo(*pts[0])
    for pair in pts[1:]:path.lineTo(*pair)
    path.close()
    paint=skia.Paint(AntiAlias=True,Color=skia.ColorWHITE)
    if border:
        paint.setStyle(skia.Paint.kStrokeAndFill_Style)
        paint.setStrokeWidth(4.05 if shape=='pointer' else 4.65)
        paint.setStrokeJoin(skia.Paint.kRound_Join)
    canvas.drawPath(path,paint)
    return Image.fromarray(surf.makeImageSnapshot().toarray()[:,:,3].copy())

def icon(name,extent=256):
    if name=='star':return svg_mask('asterisk.svg',extent)
    if name.split('_')[0] in POINTERS:return silhouette(name,extent)
    # Only the product symbol above comes from a third party.
    # All other glyphs are drawn for the local audio editor and CLI.
    d=extent/64
    arr=Image.new('L',(extent,extent))
    draw=ImageDraw.Draw(arr)
    def ps(*numbers):return [round(q*d) for q in numbers]
    def path(coords,w=3):draw.line(ps(*coords),fill=255,width=round(d*w),joint='curve')
    def poly(*coords):draw.polygon(ps(*coords),fill=255)
    def rounded(x,y,r,b,rad):draw.rounded_rectangle(ps(x,y,r,b),int(rad*d),fill=255)
    if name=='pause':
        rounded(14,10,26,54,3.2);rounded(38,10,50,54,3.2)
    elif name=='play':
        poly(16,12,20,10,54,30,56,32,54,34,20,54,16,52)
    elif name=='back':
        rounded(10,12,16,52,1.7)
        poly(50,13,46,12,20,30,19,32,20,34,46,52,50,51)
    elif name=='repeat':
        draw.arc(ps(8,14,32,38),180,270,fill=255,width=round(d*5.2))
        draw.arc(ps(32,26,56,50),0,90,fill=255,width=round(d*5.2))
        path([10.6,34,10.6,26],5.2);path([20,16.6,52,16.6],5.2)
        path([53.4,30,53.4,38],5.2);path([44,47.4,12,47.4],5.2)
        path([43,7,53,16.6,43,26],5.2);path([21,57,11,47.4,21,38],5.2)
    elif name=='tick':
        path([7,34,24,50,56,14],7)
    elif name=='cue':
        poly(20,7,32,7,42,32,32,57,20,57,29,32)
    elif name=='aster':
        for k in range(6):
            a=pi*k/6
            path([32-28*cos(a),32-28*sin(a),32+28*cos(a),32+28*sin(a)],4.7)
    elif name=='flag':
        poly(2,0,62,0,62,35,32,63,2,35)
    else:raise KeyError(name)
    return arr

@lru_cache(maxsize=65)
def face(family,weight,px):
    file={'sans':'geist.ttf','mono':'geistmono.ttf','inter':'inter.ttf',
        'plex':'ibmplexmono-regular.ttf' if weight<480 else 'ibmplexmono-medium.ttf'}[family]
    font=ImageFont.truetype(str(ROOT/'art'/file),size=int(px))
    if family!='plex':
        axes=font.get_variation_axes()
        settings=[int(clamp(weight if b'Weight' in a['name'] else a['default'],a['minimum'],a['maximum'])) for a in axes]
        font.set_variation_by_axes(settings)
    return font

class Atlas:
    def __init__(self):
        self.sheet=Image.new('L',(GX,GY))
        self.cache={}
        self.bins=[]
        self.edges=[]
        self.area=0
        self.top=0
    def __len__(self):return len(self.cache)
    def place(self,img,source,left=0.,top=0.,advance=0.):
        w,h=img.size
        assert w<GX-2*GUTTER and h<GY-2*GUTTER,(w,h)
        bw=int((w+2*GUTTER+3)//4*4)
        bh=int((h+2*GUTTER+7)//8*8)
        row=None
        for line in self.bins:
            if line[2]+bw>GX or line[1]<bh:continue
            if line[1]>bh+32:continue
            if row is None or line[1]<row[1]:row=line
        if row is None:
            row=[self.top,bh,0]
            self.bins.append(row)
            self.top+=bh
            if self.top>GY:raise ValueError(('mask atlas full',self.stats(),len(self.cache)))
        x=row[2]+GUTTER
        y=row[0]+GUTTER
        row[2]+=bw
        self.sheet.paste(img,(x,y))
        self.edges.append((x,y,w,h))
        self.area+=w*h
        return Sprite((x,y,w,h),source,left,top,advance)
    def stats(self):
        return f'{len(self.cache)} sprites | {self.area/1e6:.1f} MP masks | rows to {self.top}/{GY}'
    def icon(self,name):
        if name in self.cache:return self.cache[name]
        extent=640 if name=='star' else (384 if name.split('_')[0] in POINTERS else 192)
        img=icon(name,extent)
        if name=='star':
            # Fit to optical ink, independent of the SVG viewport.
            img=img.crop(img.getbbox())
        sprite=self.place(img,max(img.size))
        self.cache[name]=sprite
        return sprite
    def text(self,s,font='sans',weight=460,track=0.,resolution=None):
        n=resolution or (163 if font in ('sans','inter') else 106)
        key=(s,font,weight,track,n)
        if key in self.cache:return self.cache[key]
        f=face(font,weight,n)
        initial=n/2
        margin=int(n*.55)
        bl=int(n*1.35)
        im=Image.new('L',(int(f.getlength(s)+2*n+max(0,track)*n*len(s)),2*n))
        pen=ImageDraw.Draw(im)
        if track==0:
            pen.text((margin,bl),s,font=f,anchor='ls',fill=255)
            advance=f.getlength(s)
        else:
            dx=0.
            for i,ch in enumerate(s):
                pen.text((margin+dx,bl),ch,font=f,anchor='ls',fill=255)
                if i+1<len(s):
                    dx+=f.getlength(ch+s[i+1])-f.getlength(s[i+1])+track*n
                else:dx+=f.getlength(ch)
            advance=dx
        ext=im.getbbox() or (margin,bl,margin+1,bl+1)
        sprite=self.place(im.crop(ext),n,ext[0]-margin,ext[1]-bl,advance)
        self.cache[key]=sprite
        return sprite

