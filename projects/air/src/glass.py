from common import *
import uharfbuzz as hb

def rect(x,y,w,h):return sk.Rect.MakeXYWH(x,y,w,h)
def rr(x,y,w,h,r):return sk.RRect.MakeRectXY(rect(x,y,w,h),r,r)
def rounded(c,x,y,w,h,r,ink='FFFFFF',opacity=1,stroke=0):
 c.drawRoundRect(rect(x,y,w,h),r,r,paint(ink,opacity,stroke))
def rule(c,x,y,x2,y2,stroke=1,ink='14171D',opacity=1):
 c.drawLine(x,y,x2,y2,paint(ink,opacity,stroke))
@lru_cache(maxsize=64)
def shadow_image(w,h,r,b,ink):
 k=min(2.,6./b)
 margin=round(3.55*b*k+2)
 bw=max(1,round(w*k));bh=max(1,round(h*k))
 s,c=surf(bw+2*margin,bh+2*margin)
 p=paint(ink)
 p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,b*k,True))
 c.drawRoundRect(rect(margin,margin,bw,bh),r*k,r*k,p)
 return s.makeImageSnapshot(),margin*w/bw,margin*h/bh
def shadow(c,x,y,w,h,r,d=6,b=17,a=.21,ink='0C1731',dx=0):
 if a<.0005 or w<=0 or h<=0:return
 if c.quickReject(rect(x+dx-b*4,y+d-b*4,w+b*8,h+b*8)):return
 if b>=2.:
  image,mx,my=shadow_image(round(w,2),round(h,2),round(r,2),round(b,2),ink)
  c.drawImageRect(image,rect(x+dx-mx,y+d-my,w+2*mx,h+2*my),sample(0.),sk.Paint(Alphaf=clip(a)))
 else:
  p=paint(ink,a)
  p.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,b,True))
  c.drawRoundRect(rect(x+dx,y+d,w,h),r,r,p)
def fill(c,x,y,w,h,r,colors,horiz=False):
 a=(x,y);b=(x+w,y) if horiz else (x,y+h)
 p=sk.Paint(AntiAlias=True)
 p.setShader(sk.GradientShader.MakeLinear([a,b],[rgba(q) for q in colors],None,sk.TileMode.kClamp))
 c.drawRoundRect(rect(x,y,w,h),r,r,p)
def blurry(a,f=8,sigma=17):
 w,h=a.shape[1::-1]
 b=cv.resize(a,(int(w/f),int(h/f)),interpolation=cv.INTER_AREA)
 b=cv.GaussianBlur(b,(0,0),sigma/f)
 return skimage(b)
@lru_cache(10)
def shapedfont(k):
 p=(proj.parent/'assets'/(['Text.ttf','Book.ttf','Display.ttf','Semibold.ttf'][k]))
 f=hb.Face(p.read_bytes());font=hb.Font(f);font.scale=(f.upem,f.upem)
 return font,f.upem
@lru_cache(800)
def glyphs(s,f):
 hf,upm=shapedfont(f)
 buf=hb.Buffer();buf.add_str(s);buf.guess_segment_properties();hb.shape(hf,buf,{'kern':True,'calt':True,'liga':True})
 pen=0;inds=[];ps=[]
 for g,p in zip(buf.glyph_infos,buf.glyph_positions):
  inds.append(g.codepoint);ps.append(((pen+p.x_offset)/upm,-p.y_offset/upm));pen+=p.x_advance
 return inds,ps,pen/upm
def measure(s,sz,f=0,kern=-.018):
 a,_,w=glyphs(s,f)
 return (w+kern*max(0,len(a)-1))*sz
@lru_cache(2048)
def typeset(s,sz,f,kern):
 inds,ps,w=glyphs(s,f)
 ft=font(sz,f)
 xy=[sk.Point(sz*(v[0]+i*kern),sz*v[1]) for i,v in enumerate(ps)]
 builder=sk.TextBlobBuilder()
 builder.allocRunPos(ft,inds,xy)
 return builder.make(),(w+kern*max(0,len(inds)-1))*sz
@lru_cache(1024)
def vector_letter(i,f):
 return font(128.,f).getPath(i)
@lru_cache(1536)
def vector_line(s,sz,f,kern):
 indices,positions,w=glyphs(s,f)
 p=sk.Path()
 for j,(index,(x,y)) in enumerate(zip(indices,positions)):
  letter=vector_letter(index,f)
  if letter:
   p.addPath(letter,128.*(x+j*kern),128.*y)
 p.transform(sk.Matrix.Scale(sz/128.,sz/128.))
 return p,(w+kern*max(0,len(indices)-1))*sz
PATH_TEXT=True
def text(c,s,x,y,sz,col='14171D',f=0,align=0,kern=-.018,opacity=1):
 if not s:return 0.
 if PATH_TEXT:
  outline,w=vector_line(s,sz,f,kern)
  c.save();c.translate(x-align*w,y)
  c.drawPath(outline,paint(col,opacity));c.restore()
  return w
 obj,w=typeset(s,sz,f,kern)
 c.drawTextBlob(obj,x-align*w,y,paint(col,opacity))
 return w
def glass(c,x,y,w,h,r,bg=None,frost=.67,sh=.25,tint='F2FAFF',weight=1):
 if c.quickReject(rect(x-88.,y-88.,w+176.,h+191.)):return
 if sh>0:
  shadow(c,x,y,w,h,r,h*.18 if h<80 else 13.,min(22.,h*.32),sh*.84)
  shadow(c,x,y,w,h,r,1.3,3.8,sh*.45)
 c.save()
 c.clipRRect(rr(x,y,w,h,r),doAntiAlias=True)
 if bg:bg(c)
 rounded(c,x-1.,y-1.,w+2,h+2,r,tint,frost)
 fill(c,x,y,w,h,r,[rgba('FFFFFF',.17),rgba('FFFFFF',.015),rgba('BEDEFF',.052)])
 c.restore()
 rounded(c,x,y,w,h,r,'111924',.168,.85*weight)
 rounded(c,x+.6*weight,y+.56*weight,w-1.2*weight,h-1.12*weight,max(0.,r-.6*weight),'FFFFFF',.63,1.21*weight)
 rounded(c,x+1.24*weight,y+1.18*weight,w-2.48*weight,h-2.36*weight,max(0.,r-1.2*weight),'FFFFFF',.13,1.31*weight)
def search(c,x,y,r,col='24313E',alpha=1,stroke=2.1):
 p=paint(col,alpha,stroke)
 shape=sk.Path()
 shape.addCircle(x-r*.26,y-r*.26,.734*r)
 shape.moveTo(x+r*.27,y+r*.27);shape.lineTo(x+r*.91,y+r*.91)
 c.drawPath(shape,p)
def pointer(c,x,y,size=25,press=0):
 c.save()
 c.translate(x,y)
 t=size*(1.-.086*press)/25
 c.scale(t,t)
 p=path('M0 0 L0 20.25 L4.84 15.18 L8.6 23.8 L12.34 22.09 L8.59 13.62 L15.74 13.62 Z')
 sh=paint('111620',.41)
 sh.setMaskFilter(sk.MaskFilter.MakeBlur(sk.BlurStyle.kNormal_BlurStyle,1.49,True))
 c.save();c.translate(.46,1.74);c.drawPath(p,sh);c.restore()
 c.drawPath(p,paint('FFFFFF',1,2.52));c.drawPath(p,paint('0D0E11'));c.restore()
def folder(c,x,y,w,alpha=1):
 c.save();c.translate(x,y);c.scale(w/56,w/56)
 if alpha<1:c.saveLayerAlpha(rect(-1.,-1.,58.,58.),round(255*clip(alpha)))
 fill(c,2,6,22,10,3.4,['72D9FC','2A98F8'])
 fill(c,2,10,52,36,4,['53BFF6','1D83DF'])
 rounded(c,3.2,13,49.5,26,2.8,'E1EEFF')
 fill(c,2,14.4,52,32,4,['89D7FF','2AB5FF','2795F4'])
 rounded(c,2,14.4,52,32,4,'2B96E0',.46,.65)
 if alpha<1:c.restore()
 c.restore()
@lru_cache(None)
def apple():
 import deck
 a=deck.logo(185)
 m=np.zeros((*a.shape,4),'u1')
 m[:,:,3]=a
 return skimage(m,False)
def colortint(c,img,x,y,w,h,col,opacity=1):
 p=sk.Paint(Alphaf=opacity)
 p.setColorFilter(sk.ColorFilters.Blend(hexcol(col),sk.BlendMode.kSrcIn))
 c.drawImageRect(img,rect(x,y,w,h),sample(0.),p)
def icon(c,name,x,y,r=12,col='192736',alpha=1,stroke=1.77):
 c.save();c.translate(x,y);c.scale(r/12.,r/12.)
 p=paint(col,alpha,stroke)
 def draw(d,b=None):c.drawPath(path(d),b or p)
 def cir(x,y,r):c.drawCircle(x,y,r,p)
 def lin(x,y,a,b):c.drawLine(x,y,a,b,p)
 if name=='files':draw('M-10.55 5.94 L-10.55 -6.73 Q-10.55 -8.67 -8.54 -8.67 L-3.54 -8.67 Q-2.71 -8.67 -1.6 -7.51 L-.17 -6.22 L8.8 -6.22 Q10.68 -6.22 10.68 -4.1 L10.68 6.08 Q10.68 8.19 8.62 8.19 L-8.5 8.19 Q-10.55 8.19 -10.55 5.94 Z M-10.55 -3.1 L10.68 -3.1')
 if name=='apps':
  b=paint(col,alpha,2.75)
  draw('M1.72 -9.4 L-5.06 3.08 M-1.81 -9.4 L-.21 -6.57 M-9.62 3.27 L2.1 3.27 M1.5 -2.01 L7.8 8.85 M4.3 3.27 L9.63 3.27 M-6.94 7.3 L-7.9 8.8',b)
 if name=='actions':
  draw('M-9.02 -.96 Q-12.31 -3.74 -8.64 -6.54 L-2.2 -10.53 Q0 -11.88 2.19 -10.53 L8.88 -6.3 Q12.06 -3.87 8.9 -1.36 L2.36 2.88 Q0 4.24 -2.47 2.88 Z M-6.2 1.17 L-9.42 3.16 Q-11.71 5.33 -8.21 7.23 L-2.33 11.03 Q0 12.21 2.49 10.89 L9.27 6.51 Q11.34 4.54 9.18 3.06 L6.14 1.17')
 if name=='clipboard':
  draw('M-9.39 -5.53 Q-9.39 -7.21 -7.7 -7.21 L-2.38 -7.21 L4.04 -1.03 L4.04 10.17 Q4.04 12.08 2.28 12.08 L-7.52 12.08 Q-9.39 12.08 -9.39 10.28 Z M-2.24 -7.21 L-2.24 -2.54 Q-2.24 -.8 -.67 -.8 L4.04 -.8 M-4.39 -7.21 L-4.39 -10.4 Q-4.39 -12 -2.79 -12 L2.62 -12 L9.37 -5.62 L9.37 5.06 Q9.37 6.93 7.53 6.93 L4.04 6.93 M2.62 -12 L2.62 -7.11 Q2.62 -5.34 4.42 -5.34 L9.37 -5.34')
 if name=='share':draw('M-4.4 -6.83 L0 -11.39 L4.43 -6.83 M0 -11.39 L0 3.11 M-4 -3.5 L-7.4 -3.5 Q-9 -3.5 -9 -.92 L-9 8.92 Q-9 10.78 -6.68 10.78 L6.61 10.78 Q9 10.78 9 8.75 L9 -.94 Q9 -3.5 7 -3.5 L4 -3.5')
 if name=='trim':
  rounded(c,-7.,-6.,14.,12.,1.4,col,alpha,1.73);lin(-5.09,-2.14,-5.09,2.14);lin(5.09,-2.14,5.09,2.14)
  draw('M-13 -2.29 L-8.93 .0 L-13 2.29 Z M13 -2.29 L8.93 .0 L13 2.29 Z',paint(col,alpha))
 if name=='close':
  c.drawCircle(0,0,11.1,paint(col,alpha))
  draw('M-4.12 -4.12 L4.12 4.12 M-4.12 4.12 L4.12 -4.12',paint('EEEEEE',.95,2.6))
 if name=='full':
  c.drawCircle(0,0,11.1,paint(col,alpha))
  draw('M-5.24 -5.24 L3.48 -5.24 L-5.24 3.48 Z M5.24 5.24 L-3.48 5.24 L5.24 -3.48 Z',paint('EEEEEE',.95))
 if name=='play':draw('M-6.42 -10.1 Q-6.42 -11.37 -5.44 -10.78 L10.74 -.87 Q12.02 .0 10.76 .8 L-5.46 10.64 Q-6.42 11.06 -6.42 10.2 Z',paint(col,alpha))
 if name=='pause':
  for t in [-8.23,2.24]:rounded(c,t,-10.65,5.99,21.3,1.64,col,alpha)
 c.restore()
@dataclass
class View:
 x:float=735.
 y:float=478.
 w:float=1470.
 roll:float=0.
 @staticmethod
 def place(x,y,w,u=.5,v=.5,roll=0):
  return View(x+(0.5-u)*w,y+(0.5-v)*w*9/16,w,roll)
 def start(self,w=1920,h=1080,background='C9DDF0'):
  s,c=surf(w,h,hexcol(background))
  c.translate(w*.5,h*.5);c.scale(w/self.w,w/self.w)
  c.rotate(self.roll);c.translate(-self.x,-self.y)
  return s,c
 def project(self,x,y):
  a=radians(self.roll);px,py=x-self.x,y-self.y
  return ((px*cos(a)-py*sin(a))*1920/self.w+960,(px*sin(a)+py*cos(a))*1920/self.w+540)
class Paper:
 def __init__(self,img):
  self.art=skimage(img);self.blurred=blurry(img,7,32)
  self.width=1470.;self.height=955.5
 def backdrop(self,c):overlay(c,self.art,0.,0.,self.width,self.height)
 def fog(self,c):overlay(c,self.blurred,0.,0.,self.width,self.height)
 def spot(self,c,show=1,query='',results=0,age=.2,open_t=0,focus=0):
  # Search field and four independent browse-mode controls. 638.0 by 56.0 pt.
  x0=416.;y0=329.
  c.save()
  c.translate(x0+188.,y0+28.)
  z=.858+.142*show;c.scale(z,z);c.translate(-x0-188.,-y0-28.)
  def bg(dst):
   dst.save();dst.translate(x0+188.,y0+28.);dst.scale(1./z,1./z);dst.translate(-x0-188.,-y0-28.)
   self.fog(dst);dst.restore()
  width=375.+265.*results
  height=56.+results*122.
  glass(c,x0,y0,width,height,28,bg,.715,.254)
  search(c,x0+31.,y0+28.,11.63,'38424D',.79,2.02)
  a=text(c,query,x0+59.5,y0+37.3,24.5,'1D2329',0,kern=-.038)
  if not query:text(c,'Spotlight Search',x0+59.5,y0+37.3,24.5,'3B444B',0,kern=-.038,opacity=.71*smooth(show,.21,.94))
  if age%1.<.71:rounded(c,x0+58.2+a,y0+12.1,2.01,31.8,.9,'0A84FF',show)
  c.restore()
  if results<.98:
   for j,name in enumerate(['apps','files','actions','clipboard']):
    x=x0+412.+65.7*j
    z=.06+.94*out(show,j*.146, .56+j*.146)
    retreat=out(results,.0,.205,1.58)
    x+=14.*retreat
    z*=1.-retreat
    if z<.075:continue
    y=y0+28.
    r=28.*z
    glass(c,x-r,y-r,2*r,2*r,r,self.fog,.67,.26)
    icon(c,name,x,y,12*z,'1D3445',.728)
  if results>.78:
   a=smooth(results,.78,1.)
   c.save();c.clipRRect(rr(x0,y0,width,height,28.),doAntiAlias=True)
   rule(c,x0+17.,y0+55.,x0+width-19.,y0+55.,.81,'192A41',.134*a)
   text(c,'Top Hits',x0+22.,y0+84.,14.6,'26313D',1,opacity=a*.56)
   row_y=y0+92.+3.*a
   row_h=min(65.,height-(row_y-y0)-10.)
   center=row_y+row_h*.5
   rounded(c,x0+9.,row_y,width-20.,row_h,15.2,'0575F6',a)
   if focus:rounded(c,x0+9.,row_y,width-20.,row_h,15.2,'03155D',focus*.19)
   iconSize=min(53.,row_h-6.)-focus*2.7
   folder(c,x0+48.5-.5*iconSize,center+1.-.5*iconSize,iconSize,a)
   text(c,'Morpho',x0+88.,center-3.5,18.,'FFFFFF',1,opacity=a)
   text(c,'Folder',x0+88.,center+16.5,14.77,'FFFFFF',0,opacity=a*.86)
   text(c,'Movies',x0+width-37.,center+6.5,14.7,'FFFFFF',0,1,opacity=a*.91)
   c.restore()
def glass_test():
 w,h=1280,720
 im=np.zeros((1040,1600,4),'u1');im[:]=[186,211,243,255]
 p=Paper(im)
 s,c=View(735.,357.,895.).start(w,h)
 p.backdrop(c);p.spot(c)
 save(pixels(s),proof/'spotbase.png')
if __name__=='__main__':glass_test()
