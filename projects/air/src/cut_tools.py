from finder import *
LIGHT='D3D3D4';GRAY='959598';ACCENT='6363F4';INK='1F1F1F'
YELLOW='FFCA14';SURFACE='353535'
def check(c,x,y,size,ink=ACCENT,enabled=True):
 rounded(c,x-size*.5,y-size*.5,size,size,size*.2,ink)
 if enabled:
  c.save();c.translate(x,y);c.scale(size/12.,size/12.)
  c.drawPath(path('M-3.1 -.2 L-.25 3.37 L4.17 -3.72'),paint('1C1C1D',1,1.55));c.restore()
def tool(c,key,x,y,height=18.,ink=LIGHT,alpha=1.,weight=1.36):
 c.save();c.translate(x,y);c.scale(height/20.,height/20.)
 p=paint(ink,alpha,weight);q=paint(ink,alpha)
 def poly(d,solid=False,color=None):c.drawPath(path(d),color or (q if solid else p))
 def square(x,y,w,h,r=1.15,solid=False):c.drawRoundRect(rect(x,y,w,h),r,r,q if solid else p)
 def seg(x,y,x1,y1):rule(c,x,y,x1,y1,weight,ink,alpha)
 def cir(x,y,r,solid=False):c.drawCircle(x,y,r,q if solid else p)
 if key in ['plus','new']:
  cir(0,0,8.35);seg(0,-3.84,0,3.84);seg(-3.84,0,3.84,0)
 elif key=='import':
  seg(0,-8.,0,7.5);poly('M-5.64 2.43 L0 7.72 L5.65 2.43')
 elif key=='lock':
  cir(-4.22,0.,4.57);seg(.38,0.,8.75,0.);seg(6.39,.14,6.39,4.14);seg(3.43,.14,3.43,2.77)
 elif key=='status':
  c.drawArc(rect(-8.57,-8.57,17.14,17.14),-17.,313.,False,p)
  poly('M-3.82 -.7 L-.63 2.72 L7.8 -7.23')
 elif key=='refresh':
  c.drawArc(rect(-5.81,-4.29,11.31,11.32),-107.,238.,False,p)
  poly('M-1.3 -7.75 L-5.23 -3.91 L-1.28 .08 M-5.23 -3.91 L.2 -3.91')
 elif key=='screen':
  square(-9.85,-7.42,19.7,14.84,1.57);seg(-4.35,7.43,-4.35,-7.43)
 elif key in ['browser','inspector','timeline']:
  square(-9.76,-7.53,19.52,15.06,1.36)
  if key=='timeline':square(-9.12,2.25,18.22,4.62,.29,True)
  else:square(-9.12 if key=='browser' else 3.91,-6.9,5.21,13.8,.27,True)
 elif key in ['left','right','below']:
  c.rotate(180 if key=='right' else -90 if key=='below' else 0)
  poly('M2.92 -5.33 L-2.93 .0 L2.92 5.33')
 elif key=='exchange':
  poly('M-7.9 -3.15 L-7.9 6.56 Q-7.9 8.19 -6.31 8.19 L6.31 8.19 Q7.9 8.19 7.9 6.56 L7.9 -3.15 M0 .77 L0 -9.05 M-4.1 -4.95 L0 -9.05 L4.1 -4.95')
 elif key in ['library','event','star']:
  star=path('M0 -5.21 L1.35 -1.6 L5.27 -1.64 L2.12 .61 L3.35 4.52 L0 2.15 L-3.35 4.52 L-2.12 .61 L-5.27 -1.64 L-1.35 -1.6 Z')
  if key=='star':c.drawPath(star,q)
  else:
   if key=='library':
    c.save();c.rotate(-7.3)
    for j in [-9.42,-5.,-.58,3.84]:c.drawPath(path(f'M{j} -9.92 L{j+2.5} -9.92 L{j+4.78} -7.23 L{j+2.23} -7.23 Z'),q)
    c.restore()
    for j in [-9.42,-5.,-.58,3.84]:c.drawPath(path(f'M{j} -3.74 L{j+2.5} -3.74 L{j+4.78} -6.36 L{j+2.23} -6.36 Z'),q)
    square(-9.51,-3.43,19.02,13.71,1.15,True);c.translate(0.,3.12)
   else:square(-8.63,-8.64,17.26,17.28,1.85,True)
   c.drawPath(star,paint(INK,alpha))
 elif key=='events':
  for dx in [-5.,5.]:
   for dy in [-5.,5.]:
    c.save();c.translate(dx,dy);tool(c,'event',0,0,10.45,ink,alpha);c.restore()
 elif key=='folder':
  square(-9.,-4.21,18.,10.79,.79,True)
  poly('M-9 -5.31 L-9 -7.63 L-3.54 -7.63 L-2.29 -6.87 L9 -6.87 L9 -5.31 Z',True)
 elif key in ['photos','titles']:
  square(-3.62,-8.55,13.71,11.44,2.,True)
  cir(3.81,-3.32,3.87)
  square(-9.76,-4.21,13.22,13.31,1.61,True)
  if key=='photos':poly('M-5.34 4.2 L-5.34 -.08 L.64 -1.24 L.64 4.34 C-1.11 6.39 -3.24 4.77 -1.21 3.27 L-.21 3.13 L-.21 .17 L-4.4 1.11 L-4.4 5.71 C-6.38 8.73 -10.52 4.99 -5.34 4.2 Z',True,paint(INK))
  else:text(c,'T',-2.94,6.32,11.44,INK,1,.5)
 elif key in ['film','movies']:
  square(-9.65,-7.47,19.3,14.94,.39)
  for yy in [-5.1,-1.7,1.7,5.1]:
   for xx in [-8.,8.]:square(xx-.63,yy-.93,1.26,1.86,.09,True)
  seg(-6.25,-6.64,-6.25,6.64);seg(6.25,-6.64,6.25,6.64);seg(-6.25,0.,6.25,0.)
 elif key=='list':
  for yy in [-5,0,5]:seg(-7,yy,7,yy)
 elif key=='sort':
  for yy in [-5,0,5]:seg(-7,yy,7,yy);cir(-2.-yy*.44,yy,2.22,True)
 elif key=='sound':
  poly('M-9 -2.92 L-5 -2.92 L0 -7.55 L0 7.55 L-5 2.92 L-9 2.92 Z',True)
  for rad in [4.1,7.49]:c.drawArc(rect(-rad,-rad,2*rad,2*rad),-48.,96.,False,p)
 elif key=='circle':
  cir(0,0,8.4,True)
  poly('M-1.23 -1.34 L.4 -1.34 L-.85 4.23 L.98 4.23 M1.47 -4.74 L1.47 -4.44',False,paint(INK,1,1.82))
 elif key=='lock-tab':
  square(-5.66,-1.4,11.32,8.12,1.03,True)
  poly('M-3.76 -1.51 L-3.76 -3.61 C-3.76 -8.67 3.76 -8.67 3.76 -3.61 L3.76 -1.51')
 elif key=='view':
  square(-9.,-5.44,18.,10.88,.97)
  for yy in [-6.,4.]:
   for xx in [-9.74,7.74]:square(xx,yy,2.32,2.32,.19,True)
 elif key=='magic':
  poly('M-6.73 8.31 L4.69 -3.14 L2.77 -5.11 L-8.74 6.21 Z M-1.06 -.98 L.83 .95')
  poly('M-4.63 -9.47 L-3.63 -6.81 L-.88 -5.82 L-3.65 -4.67 L-4.85 -2. L-5.83 -4.71 L-8.61 -5.7 L-5.7 -6.78 Z M7.28 -.63 L8.13 1.26 L10.12 2.1 L8.13 2.8 L7.4 4.84 L6.61 2.92 L4.44 2.21 L6.55 1.32 Z',True)
 elif key=='timing':
  c.drawArc(rect(-8.43,-7.77,16.86,16.86),134.,272.,False,p);seg(0,.71,4.7,-4.37);cir(0,.71,1.43,True)
 elif key=='fullscreen':
  # Deliberately little negative space between the outer chevrons, exactly as on the viewer.
  poly('M1.5 -1.5 L8.22 -8.13 M2.78 -8.13 L8.22 -8.13 L8.22 -2.57 M-1.5 1.5 L-8.22 8.13 M-2.78 8.13 L-8.22 8.13 L-8.22 2.57 M-8.14 -.96 L-8.14 -8.13 L-.92 -8.13 M8.14 .96 L8.14 8.13 L.92 8.13')
 elif key=='select':
  poly('M-4.37 -8.94 L-4.32 6. L-.86 2.73 L2.18 9.02 L4.82 7.77 L1.69 1.36 L6.58 1.41 Z',True)
 elif key in ['connect','insert','overwrite','append','skimming']:
  square(-5.67,-8.65,11.34,6.74,.65,key=='skimming')
  if key=='connect' or key=='skimming':square(-9.42,2.09,18.84,6.74,.65,True);seg(-4.34,-1.86,-4.34,2.46)
  elif key=='append':square(-9.62,2.09,9.12,6.74,.65,True);square(.94,2.09,8.67,6.74,.65)
  else:
   square(-9.48,2.09,5.58,6.74,.65,True);square(3.9,2.09,5.58,6.74,.65,True)
   poly('M0 -.27 L0 7.69 M-2.14 5.51 L0 7.69 L2.14 5.51')
   if key=='overwrite':seg(-4.01,8.6,4.01,8.6)
 elif key=='snap':
  square(-9.31,-3.24,18.62,6.48,.5,True)
  poly('M-5.74 -8.95 L-3.08 -5.93 L-.42 -8.95 Z M5.74 8.95 L3.08 5.93 L.42 8.95 Z',True)
 elif key=='phones':
  c.drawArc(rect(-6.89,-7.24,13.78,13.78),151.,238.,False,p)
  for xx in [-7.43,4.52]:square(xx,.13,2.91,6.32,.81,True)
 elif key=='meters':
  for i,v in enumerate([2.67,1.,4.43,7.49,4.86,3.21,1.85]):seg(2.42*i-7.26,-v,2.42*i-7.26,v)
 elif key=='effects':
  square(-6.17,-7.22,15.27,10.99,1.,True);square(-9.13,-3.57,15.27,10.99)
  square(-7.7,-2.62,12.59,6.91,.54,True)
 elif key=='transition':
  poly('M-7.4 -6.27 L7.4 6.27 L7.4 -6.27 L-7.4 6.27 Z')
 elif key=='speaker':
  square(-9.31,-3.24,8.06,6.48,.7,True);square(1.25,-3.24,8.06,6.48,.7,True);seg(-3.11,-7.47,-3.11,7.47)
 elif key=='triangle':
  poly('M-2.91 -5.89 L4.52 0 L-2.91 5.89 Z',True)
 elif key=='down':
  poly('M-5.89 -2.91 L0 4.52 L5.89 -2.91 Z',True)
 elif key=='color':
  pth=path('M-9.83 -7.67 L9.28 -6.34 L-1.43 9.05 Z')
  shader=sk.GradientShader.MakeSweep(-.6,-1.4,[hexcol(z) for z in ['FF7966','AA5BDF','5172F7','47DFA0','DBD85B','FF7966']])
  dot=paint('FFFFFF',alpha);dot.setShader(shader);c.drawPath(pth,dot)
  c.drawCircle(-.6,-1.4,2.,paint('FFFFFF',.18))
 elif key=='range':
  square(-8.34,-5.27,16.68,10.54,.8);seg(-4.19,-5.27,-4.19,5.27);seg(4.19,-5.27,4.19,5.27)
 elif key=='mark':
  poly('M0 -6.8 L5.24 0 L0 6.8 L-5.24 0 Z',True)
 elif key=='record':
  cir(0.,0.,6.8)
 elif key=='minus':
  seg(-7.,0.,7.,0.)
 elif key=='search':
  search(c,0.,0.,7.53,ink,alpha,weight)
 c.restore()
def bevel(c,x,y,w,h,r=4.,on=False,press=0):
 top='606164' if on else '515253'
 low='4D5052' if on else '474847'
 rounded(c,x,y+.93,w,h,r,'111111',.73)
 fill(c,x,y,w,h,r,[top,low])
 rounded(c,x+.32,y+.53,w-.64,h-.95,r,'F8F9FF',.048,.62)
 if press:rounded(c,x,y,w,h,r,'040509',.33*press)
def timecode(f,big=True):
 f=max(0,int(round(f)))
 return f'{f//216000:02d}:{(f//3600)%60:02d}:{(f//60)%60:02d}:{(f%60):02d}' if big else f'{(f//60)%60:02d}:{(f%60):02d}'
def time_label(c,f,x,y,size=17.2,ink='AFAFB2'):
 s=timecode(f)
 step=size*.63;punct=size*.30
 width=step*8.+punct*3.
 xx=x-width*.5
 for j,col in enumerate(s):
  w=punct if col==':' else step
  text(c,col,xx+.5*w,y,size,ink,0,.5)
  xx+=w
 return width
