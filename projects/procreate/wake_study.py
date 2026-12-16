"""Windward | two candidates for the ink lifted by the wing.

Inspect the traced outer edge and the pictorial space by using both on exactly
the same posed bird and boat frames. Frames are always painted independently.
"""
import flight
from flight import *
from PIL import Image,ImageDraw,ImageFont
@lru_cache(maxsize=3)
def inherited(width):
 # The pressure front springs from the tip as the bird passes us. Both the lifted sky and the
 # darkening pigment share its wavefront, with different delay. The negative shape is the actual logo.
 k=width/1920;h=round(width*9/16)
 x=(np.arange(width,dtype='f')[None,:]+.5)/k
 y=(np.arange(h,dtype='f')[:,None]+.5)/k
 t=(1965-x)*.0308+(420-y)*.009+2.82*np.sin(x*.0014+y*.0061)+.71*np.sin(y*.018+.6)
 v=t+jittered(width,h,357,k)*.79
 return Field(np.ascontiguousarray(v,'f'))
@lru_cache(maxsize=3)
def from_tip(w):
 # Pressure radiates out behind the lifted wing. The left edge accelerates as the
 # swallowed air departs. Wave speed along the stroke differs from speed across it.
 k,h,x,y=wave_coords(w)
 x0,y0=projected_tip(2410)
 a=x-x0;b=y-y0
 u=a+b*.17-41*np.sin(b*.0091)+17*np.sin(b*.023)
 downdraft=(np.sqrt(20.25+1.74*np.maximum(0,-u))-4.5)/.87
 back=np.maximum(0,u)/43
 span=np.where(b<0,b/51,b/41)
 t=np.hypot(span,back+downdraft)
 jitter=jittered(w,h,432,k)
 q=t+np.minimum(t*.13,1.)*(jitter*.74+.48*np.sin(y*.018+x*.008))
 return Field(np.ascontiguousarray(q+3.,'f'))
def candidates():
 fs=[2413,2422,2430,2440,2450,2460,2478,2499]
 paths=[inherited,from_tip,flight.wingfield]
 w=384;h=216
 board=Image.new('RGB',(4*w,6*(h+20)),'#123041')
 legend=ImageDraw.Draw(board)
 font=ImageFont.truetype(str(D/'src/Figtree.ttf'),16)
 for i,func in enumerate(paths):
  assert_budget()
  flight.wingfield=func;flight.advancing.cache_clear()
  for j,f in enumerate(fs):
   image=Frame(w)
   flight.fly(image,f)
   x=j%4*w;y=(2*i+j//4)*(h+20)
   rgb=cv.cvtColor(image.pix,cv.COLOR_BGRA2RGB)
   board.paste(Image.fromarray(rgb),(x,y))
   legend.text((x+10,y+h+1),f'{i}    {func.__name__}    f{f}',font=font,fill='#fdf2d6')
 board.save(D/'stills/pressure.jpg',quality=95,subsampling=0)
 flight.wingfield=paths[2];flight.advancing.cache_clear()
if __name__=='__main__':candidates()
