"""Small 2D studio with real outlines. World lengths are CSS pixels unless noted."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent))
import guard
guard.gentle()
from functools import lru_cache as memo
from contextlib import contextmanager
import math, re, random, zipfile, struct
from math import sin,cos,pi,exp,sqrt,radians
import skia as sk
import uharfbuzz as hb
import numpy as np
import cv2
cv2.setNumThreads(1)
from nova import read_archive

# Product, navigation and editorial palettes
UI='#20123A'
LABEL='#42395D'
MUTED='#625A77'
PANEL='#F9F8FD'
VIOLET='#754ADD'
ORANGE='#FF7139'
PURPLE='#9059FF'
INK='#151A2E'
PAPER='#FCF8F1'
WHITE='#FFFFFF'
W=1920
H=1080
A=sk.Paint
R=sk.Rect.MakeXYWH
RND=sk.Paint.kRound_Cap
LINEAR=sk.SamplingOptions(sk.FilterMode.kLinear)
MIP=sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear)
CUBIC=sk.SamplingOptions(sk.CubicResampler.Mitchell())
SHARP=sk.SamplingOptions(sk.CubicResampler.CatmullRom())
N=sk.Paint.kStroke_Style
B=sk.BlendMode
T=sk.TileMode

def limit(x,l=0.,h=1.):return l if x<l else h if x>h else x
def lerp(a,b,t):return a+(b-a)*t
def loglerp(a,b,t):return a*(b/a)**t
def stage(t,start,end):return limit((t-start)/(end-start)) if start!=end else float(t>=start)
def smooth(t,a=0,b=1):
    x=stage(t,a,b); return x*x*(3-2*x)
def smoother(t,a=0,b=1):
    x=stage(t,a,b); return x*x*x*(x*(x*6-15)+10)
def ease(t,a=0,b=1,p=2.15,q=None):
    x=stage(t,a,b);y=x**p;return y/(y+(1-x)**(q or p))
def arrive(t,a=0,b=1,p=3.5):return 1-(1-stage(t,a,b))**p
def accelerate(t,a=0,b=1,p=3.5):return stage(t,a,b)**p
def wave(t,c,w):return exp(-((t-c)/w)**2)
def ramp(t,c,in_time,out_time):return smooth(t,c-in_time,c)*smooth(t,c+out_time,c)
def span(t,a,b,c,d):return smooth(t,a,b)*smooth(t,d,c)
def mix(a,b,t):return tuple(lerp(x,y,t) for x,y in zip(a,b))
def arc(p0,p1,p2,t):return mix(mix(p0,p1,t),mix(p1,p2,t),t)
def cubic(p0,p1,p2,p3,t):return mix(arc(p0,p1,p2,t),arc(p1,p2,p3,t),t)

@memo(512)
def argb(s):
    if isinstance(s,int):return s
    if isinstance(s,tuple):return sk.Color(*s)
    s=s.strip('#')
    if len(s)==3:s=''.join(v+v for v in s)
    return int(('FF' if len(s)==6 else '')+s,16)
def rgba(s,a):
    c=argb(s)
    return ((round((c>>24)*limit(a)))<<24)|(c&0xffffff)
def tint(a,b,f):
    l,r=argb(a),argb(b);f=limit(f)
    return sum(round(lerp((l>>n)&255,(r>>n)&255,f))<<n for n in (24,16,8,0))
def grad(p,q,colors,loc=None):
    return sk.GradientShader.MakeLinear([p,q],[argb(z) for z in colors],loc,mode=T.kClamp)
def radial(x,y,r,colors,loc=None):
    return sk.GradientShader.MakeRadial((x,y),r,[argb(z) for z in colors],loc,mode=T.kClamp)
def ink(col=UI,op=1,sw=0,blur=0,blend=None,dashes=None,phase=0):
    if isinstance(col,sk.Shader):
        p=A(AntiAlias=True,Dither=True,Shader=col);p.setAlphaf(limit(op))
    else:p=A(AntiAlias=True,Color=rgba(col,op))
    if sw>0:
        p.setStyle(N);p.setStrokeWidth(sw);p.setStrokeJoin(sk.Paint.kRound_Join);p.setStrokeCap(RND)
    if blur>.01:p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,blur))
    if blend is not None:p.setBlendMode(blend)
    if dashes is not None:p.setPathEffect(sk.DashPathEffect.Make(dashes,phase))
    return p

def rect(c,x,y,w,h,col=WHITE,r=0,op=1,sw=0,blur=0,blend=None,dashes=None,phase=0):
    if op<=0 or h<=0 or w<=0:return
    brush=ink(col,op,sw,blur,blend,dashes,phase)
    if r:c.drawRoundRect(R(x,y,w,h),r,r,brush)
    else:c.drawRect(R(x,y,w,h),brush)
def center_rect(c,x,y,w,h,*args,**kw):rect(c,x-w/2,y-h/2,w,h,*args,**kw)
def circ(c,x,y,r,col=WHITE,op=1,sw=0,blur=0):
    if r>0 and op>0:c.drawCircle(x,y,r,ink(col,op,sw,blur))
def oval(c,x,y,rx,ry,col=WHITE,op=1,sw=0,blur=0):
    if rx>0 and ry>0 and op>0:c.drawOval(R(x-rx,y-ry,2*rx,2*ry),ink(col,op,sw,blur))
def seg(c,x0,y0,x1,y1,col=UI,sw=1,op=1,dashes=None,blur=0):
    if op>0:c.drawLine(x0,y0,x1,y1,ink(col,op,sw,blur,dashes=dashes))
def line(c,p,q,*args,**kw):seg(c,*p,*q,*args,**kw)
def poly(pts,close=False):
    p=sk.Path()
    p.moveTo(*pts[0])
    for xy in pts[1:]:p.lineTo(*xy)
    if close:p.close()
    return p
def draw(c,path,col,sw=0,op=1,blur=0,**kw):
    if op<=0:return
    c.drawPath(path,ink(col,op,sw,blur,**kw))
@memo(14)
def shade_texture(w,h,r,hue,s):
    pad=math.ceil(80*s)
    sheet,b=canvas(w+pad*2,h+pad*2)
    b.clear(0);b.translate(pad,pad)
    rect(b,2*s,13*s,w-4*s,h,hue,r,.62,blur=21*s)
    rect(b,.6*s,4*s,w-1.2*s,h,hue,r,.52,blur=5*s)
    rect(b,0,s,w,h,hue,r,.43,blur=1.5*s)
    return sheet.makeImageSnapshot(),pad
def interior(c,x,y,w,h,gap=0):
    b=c.getLocalClipBounds()
    return b.left()>x+gap and b.top()>y+gap and b.right()<x+w-gap and b.bottom()<y+h-gap
def shadow(c,x,y,w,h,r,op=.16,hue='#231536',s=1):
    if op<=0 or interior(c,x,y,w,h,r+1):return
    if w>=1000 and h>=650:
        cw,ch,rad,spread=640,360,7,.5
    elif w>=300 and h<.62*w:
        cw,ch,rad,spread=512,288,13,1.08
    else:
        cw,ch,rad,spread=max(1,round(w)),max(1,round(h)),round(r),round(s,2)
    im,pad=shade_texture(cw,ch,rad,hue,spread)
    dx,dy=pad*w/cw,pad*h/ch
    # Omit the interior that the opaque window immediately covers.
    with local(c):
        if min(w,h)>10:c.clipRRect(sk.RRect.MakeRectXY(R(x+1,y+1,w-2,h-2),r,r),sk.ClipOp.kDifference,False)
        c.drawImageRect(im,R(x-dx,y-dy,w+2*dx,h+2*dy),LINEAR,A(Alphaf=limit(op)))

def clip(c,x,y,w,h,r=0,aa=True):
    if r>0:c.clipRRect(sk.RRect.MakeRectXY(R(x,y,w,h),r,r),sk.ClipOp.kIntersect,aa)
    else:c.clipRect(R(x,y,w,h),sk.ClipOp.kIntersect,aa)
@contextmanager
def local(c,x=0,y=0,z=1,angle=0):
    c.save()
    if x or y:c.translate(x,y)
    if z!=1:c.scale(z,z)
    if angle:c.rotate(angle)
    try:yield c
    finally:c.restore()
@contextmanager
def opacity(c,alpha=1,bounds=None,blur=0):
    if alpha>=.9999 and blur<=0:yield c;return
    p=A(Alphaf=limit(alpha))
    if blur>0:p.setImageFilter(sk.ImageFilters.Blur(blur,blur))
    c.saveLayer(R(*bounds) if bounds else None,p)
    try:yield c
    finally:c.restore()
@contextmanager
def region(c,x,y,w,h,r=0):
    c.save();clip(c,x,y,w,h,r);c.translate(x,y)
    try:yield c
    finally:c.restore()
def pose(c,origin=(960,540),focus=(960,540),scale=1,roll=0,tilt=0,yaw=0,depth=2650):
    # Camera looks at 'origin' and projects it exactly to 'focus'.
    c.translate(*focus)
    if roll:c.rotate(roll)
    if tilt or yaw:
        ct,st=cos(radians(tilt)),sin(radians(tilt))
        cy,sy=cos(radians(yaw)),sin(radians(yaw))
        c.concat(sk.Matrix.MakeAll(scale*cy,scale*st*sy,0,0,scale*ct,0,scale*sy/depth,-scale*cy*st/depth,1))
    else:c.scale(scale,scale)
    c.translate(-origin[0],-origin[1])
def project(c,x,y):
    p=c.getTotalMatrix().mapXY(x,y);return p.x(),p.y()

# Keep glyph outlines from the correct font and shape with HarfBuzz before placement.
FACES={'ui':'C:/Windows/Fonts/segoeui.ttf','uis':'C:/Windows/Fonts/seguisb.ttf','web':ROOT/'files'/'instrumentsans.ttf','moz':ROOT/'files'/'mozillatext.ttf','inter':ROOT/'files'/'inter.ttf'}
@memo(8)
def fonts(family):
    path=Path(FACES[family])
    face=sk.Typeface.MakeFromFile(str(path))
    if not face:raise ValueError(path)
    return face,hb.Face(path.read_bytes())
@memo(64)
def face(family,weight):
    tf,hbf=fonts(family)
    hbo=hb.Font(hbf)
    if family in ('web','moz','inter'):
        hbo.set_variations({'wght':weight})
        Coord=sk.FontArguments.VariationPosition.Coordinate
        Coords=sk.FontArguments.VariationPosition.Coordinates
        pos=sk.FontArguments.VariationPosition(Coords([Coord(int.from_bytes(b'wght','big'),weight)]))
        tf=tf.makeClone(sk.FontArguments().setVariationDesignPosition(pos))
    n=hbf.upem
    font=sk.Font(tf,n)
    font.setHinting(sk.FontHinting.kNone);font.setSubpixel(True);font.setLinearMetrics(True)
    return font,hbo,n
@memo(1400)
def shape(text,family,weight,tracking):
    ft,hbfont,n=face(family,weight)
    b=hb.Buffer();b.add_str(text);b.guess_segment_properties();hb.shape(hbfont,b)
    ids=[v.codepoint for v in b.glyph_infos]
    if 0 in ids:raise ValueError(('missing glyph',family,text))
    paths=ft.getPaths(ids)
    path=sk.Path();x=0
    for g,p in zip(paths,b.glyph_positions):
        if g is not None:path.addPath(g,x+p.x_offset,-p.y_offset)
        x+=p.x_advance+n*tracking
    return path,(x-n*tracking)/n if paths else 0,n
def length(text,size,family='ui',weight=400,tracking=0):
    return shape(str(text),family,weight,tracking)[1]*size
def label(c,text,x,y,size=14,col=UI,family='ui',weight=400,align=.0,tracking=0,op=1,baseline=False,blur=0):
    if op<=0 or size<=0 or not text:return 0
    path,w,n=shape(str(text),family,weight,tracking)
    ratio=size/n
    # Position around a consistent optical line center, not the changing glyph bbox.
    if not baseline:y+=size*({'ui':.346,'uis':.346,'web':.351,'inter':.359,'moz':.353}[family])
    with local(c,x-align*w*size,y,ratio):draw(c,path,col,op=op,blur=blur/ratio)
    return w*size
def web(c,text,x,y,size=26,col=INK,weight=460,align=0,tracking=-.021,op=1,**kw):
    return label(c,text,x,y,size,col,'web',weight,align,tracking,op,**kw)
def mid(c,text,x,y,size=14,col=UI,**kw):return label(c,text,x,y,size,col,align=.5,**kw)
def caption(c,text,x,y,size=13,col=LABEL,align=0,op=1):
    return label(c,text,x,y,size,col,'inter',480,align,-.007,op)

# Firefox SVG icons contain a media rule that picks Nova vs Proton. Resolve its
# Nova branch and contextual paint, preserving Mozilla's native curves.
ICONS={
 'logo':'/branding/about-logo.svg','word':'/branding/firefox-wordmark.svg',
 'brand':'release-0.svg','fox':'release-1.svg',
 'side':'/browser/sidebar-collapsed.svg','sideon':'/browser/sidebar-expanded.svg',
 'back':'/browser/back.svg','forward':'/browser/forward.svg',
 'reload':'/global/icons/reload.svg','close':'/global/icons/close.svg',
 'search':'/global/icons/search-glass.svg','plus':'/global/icons/plus.svg',
 'star':'/browser/bookmark-hollow.svg','starfill':'/browser/bookmark.svg',
 'history':'/browser/history.svg','screen':'/browser/screenshot.svg',
 'menu':'/browser/menu.svg','download':'/downloads/downloads.svg',
 'reader':'/browser/reader-mode.svg','shield':'/browser/tracking-protection.svg',
 'settings':'/global/icons/settings.svg','copy':'/global/icons/edit-copy.svg',
 'check':'/global/icons/check.svg','down':'/global/icons/chevron.svg',
 'translate':'/browser/translations.svg','split':'/split-view-left-16.svg',
 'splitR':'/split-view-right-16.svg','newtab':'/browser/new-tab.svg',
 'popup':'/global/icons/open-in-new.svg','pin':'/browser/pin.svg',
 'user':'/avatar-empty-circle.svg','extension':'/extension.svg',
 'play':'/media/play-fill.svg','pause':'/media/pause-fill.svg',
 'sound':'/media/audio.svg','mute':'/media/audio-muted.svg',
 'pip':'/media/picture-in-picture-open.svg','unpip':'/media/picture-in-picture-closed.svg',
 'rewind':'/media/picture-in-picture-seekBackward-button.svg',
 'ffwd':'/media/picture-in-picture-seekForward-button.svg',
 'full':'/media/picture-in-picture-enter-fullscreen-button.svg',
 'speed':'/media/playback-speed-button.svg','cc':'/media/closed-caption-settings-button.svg',
}
@memo(256)
def svg(name,col=UI):
    f=ICONS.get(name,name)
    s=(read_archive(f).decode('utf-8') if f.startswith('/') else (ROOT/'files'/f).read_text(encoding='utf-8'))
    s=re.sub('<style[^>]*>.*?</style>','',s,flags=re.S)
    s=re.sub(r'<g class="proton".*?</g>','',s,flags=re.S)
    s=re.sub(r'<(?:path|circle|rect) class="proton"[^>]*/>','',s)
    s=re.sub(r'fill-opacity="context-fill-opacity"','',s)
    # Screenshots menu art takes a second paint from the Nova gray-60 token.
    s=s.replace('context-stroke #00fdff','#3f3e42')
    s=re.sub(r'context-fill light-dark\([^\)]*\)|context-fill|currentColor|context-stroke',col,s)
    s=re.sub(r'xmlns:xlink="[^"]+"','xmlns:xlink="http://www.w3.org/1999/xlink"',s)
    v=re.search(r'viewBox="(?:[^\"]*?)"',s)
    if v:
        dims=list(map(float,re.split(r'[ ,]+',v[0].split('"')[1])))
        w,h=dims[2:]
    else:
        w=float(re.search(r'width="([\d.]+)',s)[1]);h=float(re.search(r'height="([\d.]+)',s)[1])
    doc=sk.SVGDOM.MakeFromStream(sk.MemoryStream.MakeCopy(s.encode('utf-8')))
    if doc is None:raise ValueError(f'Cannot parse {name}: {f}')
    doc.setContainerSize(sk.Size(w,h))
    return doc,w,h
def icon(c,name,x,y,size=16,col=UI,op=1,angle=0):
    if op<=0 or size<=0:return 0
    if isinstance(col,int):
        op*=((col>>24)&255)/255
        col='#'+format(col&0xffffff,'06x')
    d,w,h=svg(name,col)
    with local(c,x,y,size/h,angle):
        c.translate(-w/2,-h/2)
        with opacity(c,op,(-1,-1,w+2,h+2)):d.render(c)
    return size*w/h

def file(p):
    p=Path(p);p=p if p.is_absolute() else ROOT/p
    data=sk.Data.MakeFromFileName(str(p))
    if data is None:raise ValueError('Missing picture '+str(p))
    im=sk.Image.MakeFromEncoded(data)
    if im is None:raise ValueError('Decode error '+str(p))
    return im
@memo(24)
def picture(name):
    p=file('files/'+name)
    if name in ('plate.png','gulf.jpg','dusky.jpg','siphon.jpg','ocean.jpg','desk.jpg','enigma.png','enigma-alt.png'):
        p=p.makeRasterImage()
    return p
def projected(c,im,src,dst):
    """Map a photographic plane once, preserving Skia's AA window edges.
    Continuous image edges lie a half pixel past the outer sample centers.
    Restrict work to the part of the image that actually meets the camera.
    """
    m=c.getTotalMatrix()
    if m.isScaleTranslate() or not im.isOpaque():return False
    bounds=m.mapRect(dst);dc=c.getDeviceClipBounds()
    l=max(math.floor(bounds.left()),dc.left());t=max(math.floor(bounds.top()),dc.top())
    r=min(math.ceil(bounds.right()),dc.right());b=min(math.ceil(bounds.bottom()),dc.bottom())
    w,h=r-l,b-t
    if w<=0 or h<=0:return True
    if w*h<14000:return False
    sx=dst.width()/src.width();sy=dst.height()/src.height()
    source=np.asarray([[sx,0,dst.x()+(.5-src.x())*sx],[0,sy,dst.y()+(.5-src.y())*sy],[0,0,1.]],np.float64)
    dest=np.asarray([[1,0,-l-.5],[0,1,-t-.5],[0,0,1.]],np.float64)
    warp=dest@np.array(m.get9()).reshape(3,3)@source
    pixels=cv2.warpPerspective(np.asarray(im),warp,(w,h),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
    cover=sk.Image.fromarray(pixels,im.colorType(),sk.kOpaque_AlphaType,copy=False)
    with local(c):
        c.clipRect(dst,sk.ClipOp.kIntersect,True)
        c.resetMatrix()
        c.drawImage(cover,l,t)
    return True
def photo(c,im,x,y,w,h,anchor=(.5,.5),zoom=1,op=1,quality=LINEAR,radius=0,filter=None):
    if min(w,h,zoom,op)<=0:return
    if isinstance(im,str):
        im=picture(im)
        if quality==LINEAR and im.hasMipmaps():quality=MIP
    s=max(w/im.width(),h/im.height())*zoom
    iw,ih=w/s,h/s
    sx,sy=(im.width()-iw)*anchor[0],(im.height()-ih)*anchor[1]
    if radius:c.save();clip(c,x,y,w,h,radius)
    src=R(sx,sy,iw,ih);dst=R(x,y,w,h)
    if op>=1 and quality==LINEAR and not filter and projected(c,im,src,dst):
        if radius:c.restore()
        return
    p=A(AntiAlias=True,Alphaf=limit(op))
    if filter:p.setColorFilter(filter)
    c.drawImageRect(im,src,dst,quality,p,sk.Canvas.kFast_SrcRectConstraint)
    if radius:c.restore()

def canvas(w=1920,h=1080):
    surf=sk.Surface(w,h)
    if not surf:raise MemoryError((w,h))
    return surf,surf.getCanvas()
def write(s,path,q=96):
    p=ROOT/path
    p.parent.mkdir(parents=True,exist_ok=True)
    s.makeImageSnapshot().save(str(p),sk.kPNG if path.endswith('.png') else sk.kJPEG,q)
def swatch():
    s,c=canvas(1280,790)
    c.clear(argb(PANEL))
    for k,j in zip(('logo','word','brand','fox'),(94,342,780,1160)):icon(c,k,j,93,135 if k in ('logo','brand','fox') else 54)
    for i,k in enumerate(ICONS):
        try:
            x,y=54+(i%14)*90,214+(i//14)*72
            icon(c,k,x,y,23 if k in ('word','brand') else 34)
            mid(c,k,x,y+30,13)
        except Exception as e: print(k,repr(e))
    for i,(fam,w) in enumerate([('ui',400),('uis',400),('inter',440),('web',450),('moz',440)]):
        label(c,'Identify the jelly  /  Sea life at 3,700 m',55,474+i*59,45,UI,fam,w,tracking=-.016)
    write(s,'style/swatch.png')
if __name__=='__main__':swatch()

