"""Soft die cut for the two actual menus.

Integrate a Gaussian penumbra around a rounded rectangle. The rectangle itself
separates into horizontal and vertical normal integrals. The missing four
corners fit into small strips and their integrals are evaluated by quadrature.
All coordinates remain in the measured units of the interface.
"""
from paper import *
from scipy.special import ndtr
@lru_cache(maxsize=1)
def nodes():
 a,b=np.polynomial.legendre.leggauss(17)
 return a.astype('f'),b.astype('f')
def softness(x,y,w,h,r,sigma,dy=0):
 y=y-dy
 s=np.float32(sigma)
 left=ndtr(x/s);right=ndtr((x-w)/s)
 top=ndtr(y/s);bot=ndtr((y-h)/s)
 out=np.multiply.outer(top-bot,left-right)
 r=min(r,w/2,h/2)
 if r<.02:return out
 # Each corner only influences its immediate neighbours.
 mode=r+3.8*s
 i=np.where((x<mode)|(x>w-mode))[0]
 j=np.where((y<mode)|(y>h-mode))[0]
 if i.size==0 or j.size==0:return out
 u,v=nodes()
 a=(u+1)*r/2.
 cut=r-np.sqrt(np.maximum(0,r*r-(r-a)**2))
 l=x[i,None]
 rr=w-l
 dg=(left[i,None]-ndtr((l-cut)/s))+((1-right[i,None])-ndtr((rr-cut)/s))
 t=y[j,None];b=h-t
 weight=(np.exp(-.5*((t-a)/s)**2)+np.exp(-.5*((b-a)/s)**2))*(v*r*.5/(2.506628275*s))
 out[np.ix_(j,i)]-=np.einsum('yv,xv->yx',weight,dg)
 return out
@lru_cache(maxsize=4)
def stamp(w,h,rad,rx,ry,sx,sy,layers):
 xpad=max(1.,4*max(s for _,s,_ in layers));ypad=xpad+max(abs(v) for v,_,_ in layers)
 n=math.ceil((w+2*xpad)*sx)+1;m=math.ceil((h+2*ypad)*sy)+1
 left=math.floor(rx-sx*xpad);top=math.floor(ry-sy*ypad)
 xs=(np.arange(n,dtype='f')+.5+left-rx)/sx
 ys=(np.arange(m,dtype='f')+.5+top-ry)/sy
 tile=np.zeros((m,n,4),np.uint8)
 remaining=np.ones((m,n),np.float32)
 for v,s,a in layers:
  remaining*=1-a*softness(xs,ys,w,h,rad,s,v)
 tile[:,:,3]=np.clip(np.rint(255-255*remaining),0,255).astype('B')
 return left,top,sk.Image.fromarray(tile,colorType=sk.ColorType.kBGRA_8888_ColorType,
                                       alphaType=sk.AlphaType.kPremul_AlphaType)
def shadow(c,l,t,w,h,rad,opacity,layers):
 if not hasattr(c,'getTotalMatrix') or opacity<=.002 or w<.04 or h<.04:return
 sx,m,tx,n,sy,ty,u0,v0,_=c.getTotalMatrix().get9()
 if abs(m)+abs(n)+abs(u0)+abs(v0)>1e-5 or sx<=0 or sy<=0:
  for dy,sigma,k in layers:rect(c,l,t+dy,l+w,t+h+dy,blur(alpha(0xff000000,k*opacity),sigma),rad)
  return
 x=l*sx+tx;y=t*sy+ty
 a=math.floor(x);b=math.floor(y)
 shiftx,shifty,img=stamp(w,h,rad,x-a,y-b,sx,sy,tuple(layers))
 c.save();c.resetMatrix()
 k=paint(alpha(WHITE,opacity))
 c.drawImage(img,a+shiftx,b+shifty,sk.SamplingOptions(),k)
 c.restore()

