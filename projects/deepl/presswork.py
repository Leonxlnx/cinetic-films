"""Carry the word Formal out of a live measured Formal tone selection.

The six source shapes come from the button at exactly the active scale.
Each changes into its editorial shape en route. The control redraws as-is.
"""
from paper import *
from permutation import whole_shape, bits, anyface

_CASE={}
def bend_f(c,a,b,q,coord,brush):
 # Correspond the FOOT, STEM and CROSSBAR explicitly. Fit the capital
 # to the lower-case path commands with degenerate curves in the corners.
 # This preserves both horizontal strokes when the cap bends into a hook.
 key=(a.path.getGenerationID(),b.path.getGenerationID())
 if key not in _CASE:
  def commands(m):
   paths=[]
   for verb,arr in sk.Simplify(m.path):
    if verb==sk.Path.kClose_Verb:continue
    if verb!=sk.Path.kMove_Verb:arr=arr[1:]
    paths.append([(float(z.x()-m.box[0])/m.w,float(z.y()-m.box[1])/m.h) for z in arr])
   return paths
  fc=commands(a);fs=commands(b)
  assert len(fc)==12 and len(fs)==22
  stem=fc[0][0][0];reach=fc[5][0][0];cap=fc[2][0][1]
  hi=fc[5][0][1];lo=fc[6][0][1]
  assert .24<stem<.34 and .40<hi<lo<.65
  source=[[(0,lo)],[(0,1)],[(stem,1)],[(stem,lo)],[(reach,lo)],[(reach,hi)],
          [(stem,hi)],[(stem,cap)],[(stem,cap),(stem,cap)],
          [(stem,cap),(.76,cap)],[(.87,cap),(.93,cap)],[(.97,cap),(1.,cap)],
          [(1.,0)],[(.965,0),(.90,0)],[(.84,0),(.76,0)],[(.56,0),(.28,0)],
          [(.12,0),(0.,0)],[(0,0),(0,0)],[(0,hi)],[(0,hi)],[(0,lo)],[(0,lo)]]
  assert all(len(u)==len(v) for u,v in zip(source,fs))
  _CASE[key]=source,fs
 src,tgt=_CASE[key]
 path=sk.Path()
 for i,(l,r) in enumerate(zip(src,tgt)):
  pts=[v-.5 for pair in zip(l,r) for v in tween(*pair,q)]
  if i==0:path.moveTo(*pts)
  elif len(pts)==2:path.lineTo(*pts)
  else:path.quadTo(*pts)
 path.close()
 xx,yy,w,h0=coord
 c.save();c.translate(xx,yy);c.scale(w,h0);draw(c,path,brush);c.restore()

def print_into(c,A,B,bx,by,z,t,end,mode=2):
 # trigger() uses x=341 and y=70 in the reference image and a 422,71 anchor.
 x0=bx+z*(341-A.w-422)
 y0=by-z
 land=B.part('formal.')
 start=A.part('Formal')
 p=gentle(t,959,991)
 if p<=0:return
 if p>=1:land.draw(c,BLUE);return
 c.save()
 cut=by-31.9*z
 clip(c,0,0,W,cut)
 touch=e(p,.41,.62)
 stem=lerp(x0,land.box[0],p)
 safeguard=land.box[0]-B.part('n').box[2]
 offset=touch*max(0,end+safeguard-stem)
 for i in range(7):
  b=B.part(5+i)
  period=i==6
  if period:
   # The final full stop belongs to the printed line and travels with the l.
   s=(start.box[2]+3.85,start.box[3]-1.7,3.4,3.4)
   a=b
  else:
   a=A.part(i)
   s=(a.x,a.y,a.w,a.h)
  xx,yy,w,h0=s
  x=lerp(x0+xx*z,b.x,p)+offset
  w=lerp(w*z,b.w,p)
  phase=min(i,5)/5
  rise=0.
  tip=0.
  if mode==1:
   vertical=p
  elif mode==2:
   vertical=gentle(t,958+phase*3.,990+phase*1.)
   rise=13*bell(p)**2*(phase-.28)
  elif mode==3:
   vertical=p
   rise=-46*bell(p)**2*(1-(phase*2-1)**2)
   tip=-6*bell(p)**2*(1-2*phase)
  elif mode==4:
   vertical=gentle(t,959+phase*4,988+phase*2.)
   rise=29*bell(p)*(phase-.27)
  else:raise ValueError(mode)
  y=lerp(y0+yy*z,b.y,vertical)+rise
  h0=lerp(h0*z,b.h,p)
  k=bell(p)
  shape=e(vertical,.12,.58)
  if i==0 and mode==4:shape=e(vertical,.21,.46)
  if i==0 and mode==2:shape=e(vertical,.168,.65)
  # A cool edge marks the point of greatest bend and recedes at either end.
  col=mix(INK,BLUE,e(p,0,.37))
  colors=[mix(col,SKY,.46*k),col,mix(col,NAVY,.43*k)]
  tone=grad((0,-.5),(0,.5),colors)
  box=(x,y,w,h0)
  if shape>=.9999 or period:
   scale=1 if mode!=4 or i!=0 else abs(cos(pi*e(p,.24,.47)))
   if scale>.0001:anyface(c,b,grad((b.x,b.box[1]),(b.x,b.box[3]),colors),box,tip,sx=scale)
  elif mode==4 and i==0:
   beta=e(p,.24,.47)
   scale=abs(cos(pi*beta))
   src=a if beta<.5 else b
   if scale>.0001:anyface(c,src,grad((src.x,src.box[1]),(src.x,src.box[3]),colors),box,tip,sx=scale)
  elif shape<=.0001:
   anyface(c,a,grad((a.x,a.box[1]),(a.x,a.box[3]),colors),box,tip)
  elif i==0 and mode==2:
   bend_f(c,a,b,shape,box,tone)
  else:
   whole_shape(c,a,b,shape,box,tone,tip)
 c.restore()

if __name__=='__main__':
 import preferences as studio
 from layout_checks import window
 from studies import board
 original=studio.formal_lift
 def demo(c,pose):
  f,k=pose
  if k==0:studio.formal_lift=lambda c,t,end:original(c,t,end,False)
  else:
   def lifting(c,t,end):
    A=studio.U(studio.FORMAL,28.1,0,0,500,align=0)
    B=studio.informal()
    bx,by,z,alpha_,slide=studio.selected_trigger(t)
    print_into(c,A,B,bx,by,z,t,end,k)
   studio.formal_lift=lifting
  studio.frame(c,f)
 points=[970,974,978,982]
 board('formal-versions',[(f,k) for k in range(5) for f in points],demo,4,375)
 window('formal-joins',[(f,k) for k in [1,2,4] for f in [970,973,976,979]],demo,
        (824,283,1176,641),4,.87)
 window('formal-seating',[(f,k) for k in [1,2,3,4] for f in [978,981,984]],demo,
        (730,128,1400,398),3,.7)
 studio.formal_lift=original

