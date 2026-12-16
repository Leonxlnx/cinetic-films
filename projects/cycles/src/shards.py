"""Localized registration work inside the true counters of merge, using two original ink fronts."""
from ink import *
import rules
ATOM=title('merge',234.,X,Y)
JOIN=0xFFCEBAFF
LEAF=0xFF83EAB9
BUD=0xFFB28CEF
END=0xFFDDCBFF
RANGE=375.
RAMP=89.
PEAK=1684.
COHERE=1710.
LOCK=1729.
INK_EDGE=0xFF101316
STAGE=0xFF0B0B12

def tintmix(a,b,u):
 return color(a,b,clamp(u))

@memo(8)
def cast(mode):
 # Rasterization is done only once, on art made in this project. Every cell stays registered to the path.
 w=890;h=296
 mask=Desk(w,h,bg=BLACK,scale=1.)
 l=X-w*.5;t=Y-h*.5
 with mask.pose(-l,-t):mask.text(ATOM,WHITE)
 data=mask.rgba()[:,:,0]
 pitch=(8.,8.,9.2,6.)[mode]
 tall=(7.8,5.1,8.7,6.)[mode]
 cells=[]
 for j in range(2,int(h/tall)-2):
  yy=(j+.5)*tall
  for i in range(2,int(w/pitch)-2):
   xx=(i+.5+(.47 if mode in (0,1,2) and j%2 else 0.))*pitch
   ix=round(xx);iy=round(yy)
   cov=float(data[iy-2:iy+3,ix-2:ix+3].mean())/255.
   if cov<.21:continue
   n=sin((i*71+j*43)*.761)*.55+.45*cos(j*22-i*.83)
   fleck=.5+.5*sin(i*22.1538-j*113.323)
   cells.append((xx+l,yy+t,i,j,n,fleck,cov))
 return tuple(cells),pitch,tall
def drive(f):
 # The field closes on both sides at a fixed velocity and only then gives up its two colors.
 t=norm(f,1674.,1718.)
 return 485.-626.*t

def combine(d,f,mode=0,amount=1.):
 if f<1674. or f>=1729.:
  d.text(ATOM,rules.MIXED if f<1674. else END);return
 radius=drive(f)
 blend=smooth(f,1709.,1729.)
 pulse=crest(f,1699.,1709.,1723.)
 width=RAMP*(1.+pulse*.12)
 for s in (-1.,1.):
  initial=rules.MIXED
  finish=color(LEAF if s<0. else BUD,END,blend)
  air=tintmix(finish,WHITE,.38*pulse)
  p0=(X+s*(radius-width),Y)
  p1=(X+s*(radius+width),Y)
  shader=grad(p0,p1,
   (.0,initial),(.108,tintmix(initial,WHITE,.54)),(.295,alpha(initial,.13)),
   (.415,alpha(air,.07)),(.59,alpha(finish,.086)),(.72,alpha(air,.19)),
   (.91,tintmix(finish,WHITE,.42)),(1.,finish))
  with d.cut((240.,280.,X,814.) if s<0 else (X,280.,1690.,814.),aa=False):
   d.text(ATOM,shader)
 cells,step,tall=cast(mode)
 paths={}
 for x,y,i,j,n,rand,cov in cells:
  s=-1. if x<X else 1.
  phase=(abs(x-X)-radius)/width
  if abs(phase)>1.21:continue
  # The two halves meet on the real stroke, with only a short excursion during the exchange.
  strength=between(phase,-1.17,-.41,.4,1.14)*amount
  if strength<.03:continue
  area=1.-clamp(abs(phase)*.91)
  body=.56+.47*cov
  z=area*area*(.77+.23*cos(i*9.3-j*7.82))*(.82+.18*n)
  speed=1.-smooth(f,1700.,1716.)
  if mode==0:
   disp=18.*speed*z
   xx=x+disp*(s*n+rand*.35)
   yy=y+disp*.55*n
   dx=step*(.444+.12*z)*body
   dy=tall*(.455-.076*z)*body
   shear=.44+.39*z
  elif mode==1:
   disp=19.*speed*z
   xx=x+disp*(n*1.72+s*(.7+rand))
   yy=y+disp*.11*n
   dx=step*(.452+.59*z*rand)*body
   dy=tall*.415*body
   shear=.05
  elif mode==2:
   disp=27.*speed*z
   xx=x+disp*(s+n*.25)
   yy=y+(n-.18)*disp
   dx=step*(.5+.11*z)*body
   dy=tall*.47*body
   shear=1.
  else:
   disp=13.*speed*z
   xx=x+disp*n
   yy=y
   dx=step*.425*body
   dy=tall*.43*body
   shear=.1
  tint=color(LEAF if s<0 else BUD,END,blend)
  tint=color(tint,WHITE,clamp(.65*rand-.07+.36*pulse))
  if n<-.52:tint=color(tint,0xFF5257AA,(-n-.52)*.58)
  a=clamp(strength*(.68+.41*cov))
  # Quantize only the private batch groups, never the gradient on the actual letter.
  tkey=(s,round(a*9.),round(max(0.,rand+n*.08)*8.))
  if tkey in paths:path,tone=paths[tkey]
  else:
   path=sk.Path()
   paths[tkey]=(path,alpha(tint,a))
  if mode==2:
   # Asymmetric diamonds on the 45-degree diagonal. The notch gives each a fine light-catching chisel.
   path.moveTo(xx-dx,yy-dy)
   path.lineTo(xx+.08*dx,yy-dy)
   path.lineTo(xx+dx,yy+.06*dy)
   path.lineTo(xx+dx,yy+dy)
   path.lineTo(xx-.02*dx,yy+dy)
   path.lineTo(xx-dx,yy-.14*dy)
  else:
   path.moveTo(xx-dx-dy*shear,yy-dy)
   path.lineTo(xx+dx-dy*shear,yy-dy)
   path.lineTo(xx+dx+dy*shear,yy+dy)
   path.lineTo(xx-dx+dy*shear,yy+dy)
  path.close()
 for path,tone in paths.values():d.path(path,tone)
 if pulse>.001:
  # Convergence is light through the last few strokes, not an overlay on the entire picture.
  close=62.+pulse*87.
  heat=grad((X-close,Y),(X+close,Y),(0.,alpha(WHITE,0.)),(.37,alpha(WHITE,.33)),(.5,WHITE),(.72,alpha(WHITE,.28)),(1.,alpha(WHITE,0.)))
  d.text(ATOM,heat,.52*pulse)
def test(d,f):
 mode=int(f//1000.)
 time0=1683.+(f%1000.)
 d.field(STAGE)
 with d.pose(s=1.91,pivot=(X,Y)):combine(d,time0,mode)
def scene(d,f):
 d.field(STAGE)
 for i in range(4):
  with d.pose(0.,-371.+247.*i,1.21,pivot=(X,Y)):
   combine(d,f,i)
  d.ui('ABCD'[i],34.,428.,Y-371.+247.*i,UI_META if False else SILVER,align=.5)
if __name__=='__main__':
 guard.budget(proj,10)
 print('cast',[(i,len(cast(i)[0])) for i in range(4)])
 d=Desk(1280);scene(d,float(sys.argv[1]) if len(sys.argv)>1 else 1696.)
 d.save('ink-a.png')
