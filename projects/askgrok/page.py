"""Two-dimensional, measured typesetting for the Grok Bot study."""
from pathlib import Path
from dataclasses import dataclass
from contextlib import contextmanager
from functools import lru_cache
import sys
import math
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
sys.path.insert(0,str(P.parents[1]/'cinetic-studio'/'scripts'))
import lettering
import skia as sk
import numpy as np
import cv2
cv2.setNumThreads(1)

# Light and dark type fields. Brand accents are deliberately absent from the conversation.
WHITE=0xffffff
BLACK=0x000000
PAPER=0xf4f5f6
SLATE=0xe0e1e2
INK=0x1d1c1d
NOTE=0x616061
DIVIDER=0xebeaeb
OUTLINE=0xbbbabb
TAG=0xe2e2e2
MENTION=0x1264a3
USER=0xe7eff6
SLACK=0x007a5a
CONFIRM_EDGE=0xb2d7cd
DECLINE=0xe01e5a
DECLINE_EDGE=0xf6bbcd
FONT_DIR=P.parent/'assets'
FACES={
    'reader': FONT_DIR/'Text.ttf',
    'name': FONT_DIR/'Display.ttf',
    'weight': FONT_DIR/'Semibold.ttf',
    'message': P/'fonts'/'Lato-Regular.ttf',
    'sender': P/'fonts'/'Lato-Bold.ttf',
}
SPACING={'reader':-.033,'name':-.035,'weight':-.026,'message':-.001,'sender':-.005}

@lru_cache(maxsize=256)
def line(copy,face='reader',spacing=None):
    if spacing is None:spacing=SPACING[face]
    return lettering.shape(FACES[face],copy,tracking=spacing)

def words(copy,size=84.,x=960.,y=540.,face='reader',spacing=None,align=.5,ink=True):
    return line(copy,face,spacing).place(size,x,y,align=align,center_ink=ink)

def left(copy,x,y,size,face='message',spacing=None):
    return words(copy,size,x,y,face,spacing,0.,False)

def paragraph(text,limit,size,face='message',spacing=None):
    # For message text only. Never wrap launch copy.
    result=[]
    for token in text.split(' '):
        if not result:result.append(token);continue
        proposed=result[-1]+' '+token
        if line(proposed,face,spacing).width(size)>limit:result.append(token)
        else:result[-1]=proposed
    return result

def tone(color,alpha=1.):
    return (min(255,max(0,round(alpha*255.)))<<24)|color

def inkpaint(rgb,alpha=1.,width=None,*,square=False):
    style=sk.Paint(AntiAlias=True,Color=tone(rgb,alpha))
    if width:
        style.setStyle(sk.Paint.kStroke_Style)
        style.setStrokeWidth(width)
        style.setStrokeJoin(sk.Paint.kMiter_Join if square else sk.Paint.kRound_Join)
        style.setStrokeCap(sk.Paint.kButt_Cap if square else sk.Paint.kRound_Cap)
    return style

def contour(points,closed=True):
    q=sk.Path()
    for i,pt in enumerate(points):
        if i:q.lineTo(*pt)
        else:q.moveTo(*pt)
    return q.close() if closed else q

def rectangle(x,y,w,h):
    return sk.Rect.MakeXYWH(x,y,w,h)

def blend(a,b,t):
    t=min(1.,max(0.,t))
    return sum(int(round(((a>>bit)&255)*(1-t)+((b>>bit)&255)*t))<<bit for bit in (0,8,16))

class Page:
    """A transparent drawing area with true 1920 by 1080 layout units at every size."""
    def __init__(self,width=1920,height=1080,rate=1.,back=None):
        self.rate=rate
        self.width=width
        self.height=height
        self.w=round(width*rate)
        self.h=round(height*rate)
        self.pixels=np.zeros((self.h,self.w,4),'uint8')
        info=sk.ImageInfo.Make(self.w,self.h,sk.kRGBA_8888_ColorType,sk.kPremul_AlphaType)
        self.surface=sk.Surface.MakeRasterDirect(info,self.pixels,self.w*4)
        self.canvas=self.surface.getCanvas()
        self.canvas.scale(rate,rate)
        if back is not None:self.clear(back)
    def clear(self,rgb):
        self.canvas.clear(tone(rgb))
    def ready(self):
        self.surface.flushAndSubmit()
        return self.pixels
    def rgb(self):
        return np.ascontiguousarray(self.ready()[:,:,:3])
    @contextmanager
    def group(self,x=0.,y=0.,k=1.):
        c=self.canvas
        c.save()
        try:
            if x or y:c.translate(x,y)
            if k!=1.:c.scale(k,k)
            yield self
        finally:c.restore()
    @contextmanager
    def clip(self,x,y,w,h,r=0.,soft=False):
        c=self.canvas
        c.save()
        try:
            if r:c.clipRRect(sk.RRect.MakeRectXY(rectangle(x,y,w,h),r,r),sk.ClipOp.kIntersect,True)
            else:c.clipRect(rectangle(x,y,w,h),sk.ClipOp.kIntersect,soft)
            yield self
        finally:c.restore()
    @contextmanager
    def through(self,path,exclude=False):
        c=self.canvas
        c.save()
        try:
            c.clipPath(path,sk.ClipOp.kDifference if exclude else sk.ClipOp.kIntersect,True)
            yield self
        finally:c.restore()
    def area(self,x,y,w,h,color,alpha=1.,rad=0.,stroke=None):
        if alpha<=0 or w<=0 or h<=0:return
        paint=inkpaint(color,alpha,stroke)
        if rad:self.canvas.drawRoundRect(rectangle(x,y,w,h),rad,rad,paint)
        else:self.canvas.drawRect(rectangle(x,y,w,h),paint)
    def rule(self,x,y,X,Y,color,width,alpha=1.,square=False):
        if alpha<=0 or width<=0:return
        self.canvas.drawLine(x,y,X,Y,inkpaint(color,alpha,width,square=square))
    def path(self,path,color=BLACK,alpha=1.,stroke=None,square=False):
        if alpha>0:self.canvas.drawPath(path,inkpaint(color,alpha,stroke,square=square))
    def text(self,run,color=BLACK,alpha=1.):
        self.path(run.path,color,alpha)
        return run
    def center(self,copy,size=84.,x=960.,y=540.,face='reader',color=BLACK,
               aa=1.,spacing=None,align=.5):
        return self.text(words(copy,size,x,y,face,spacing,align),color,aa)
    def label(self,copy,x,y,size,face='message',color=INK,aa=1.,spacing=None):
        return self.text(left(copy,x,y,size,face,spacing),color,aa)
    def paste(self,picture,x=0.,y=0.,alpha=1.,k=1.):
        if alpha<=0:return
        if isinstance(picture,Page):
            ximg=picture.surface.makeImageSnapshot()
            rate=picture.rate
        else:
            assert picture.flags['C_CONTIGUOUS']
            ximg=sk.Image.fromarray(picture,colorType=sk.kRGBA_8888_ColorType,
                    alphaType=sk.kPremul_AlphaType,copy=False)
            rate=self.rate
        w=ximg.width()/rate*k
        h=ximg.height()/rate*k
        exact=(k*self.rate==rate and abs(x*rate-round(x*rate))+abs(y*rate-round(y*rate))<.0001)
        smooth=sk.FilterMode.kNearest if exact else sk.FilterMode.kLinear
        self.canvas.drawImageRect(ximg,rectangle(x,y,w,h),
                                  sk.SamplingOptions(smooth),sk.Paint(Alphaf=alpha))

def keep(file,image):
    path=P/file
    path.parent.mkdir(exist_ok=True,parents=True)
    pixels=image.ready() if isinstance(image,Page) else image
    opts=[cv2.IMWRITE_JPEG_QUALITY,96] if path.suffix=='.jpg' else []
    rgb=cv2.cvtColor(pixels,cv2.COLOR_RGBA2BGR if pixels.shape[2]==4 else cv2.COLOR_RGB2BGR)
    if not cv2.imwrite(str(path),rgb,opts):raise OSError(path)

def metrics():
    for k,file in FACES.items():
        font=lettering.font_report(file)
        print(k,font.family,font.verdict,font.weight)
    for copy,size,face in [
        ('Meet Grok Bot,',88.,'reader'),('your AI teammate in Slack.',88.,'reader'),
        ('#launch',64.,'sender'),('When are we launching?',78.,'message'),
        ('Friday at 10 AM ET.',88.,'message'),('Email the waitlist. Ask me first.',72.,'message'),
        ('We launch Friday at 10 AM ET.',84.,'message'),('Grok Bot',102.,'name'),
        ('Allow once',28.,'sender')]:
        run=words(copy,size,face=face)
        x,y,X,Y=run.ink
        print(copy,'bounds',np.round(run.ink,1),'size',round(X-x,1),round(Y-y,1),
            'ink%',round(100.*(Y-y)/1080.,2))
if __name__=='__main__':metrics()
