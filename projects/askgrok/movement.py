"""Motion in the plane. No perspective or simulated props."""
from page import *
from dataclasses import replace
from bisect import bisect_right

def bound(t):
    return min(1.,max(0.,t))

def interp(a,b,t):
    return a+(b-a)*t

def part(t,beg,end):
    return bound((t-beg)/(end-beg))

def smooth(t,beg,end):
    m=part(t,beg,end)
    return (3.-2.*m)*m*m

def soft(t,beg,end):
    u=part(t,beg,end)
    return u*u*u*(10.+u*(6.*u-15.))

def finish(t,beg,end,power=3.):
    return 1.-(1.-part(t,beg,end))**power

@dataclass(frozen=True)
class Knot:
    at:float
    value:float
    speed:float=0.

def curve(t,*points):
    """Cubic Hermite in layout units per frame. Speeds are explicit at every node."""
    if t<=points[0][0]:return float(points[0][1])
    if t>=points[-1][0]:return float(points[-1][1])
    j=bisect_right(points,(t,math.inf))
    a=Knot(*points[j-1])
    b=Knot(*points[j])
    u=part(t,a.at,b.at)
    v=1.-u
    dt=b.at-a.at
    return (u*u*(1.+2.*v)*b.value+v*v*(1.+2.*u)*a.value
            +dt*u*v*(v*a.speed-u*b.speed))

@dataclass(frozen=True)
class Motion:
    """An affine position of an unrotated UI group."""
    x:float
    y:float
    k:float=1.
    opacity:float=1.
    def moved(self,x=0.,y=0.):
        return replace(self,x=self.x+x,y=self.y+y)
    def map(self,u=0.,v=0.):
        return self.x+self.k*u,self.y+self.k*v
    def box(self,bounds):
        x,y,X,Y=bounds
        return (*self.map(x,y),*self.map(X,Y))
    @classmethod
    def pinned(cls,x,y,k,u,v,opacity=1.):
        return cls(x-u*k,y-v*k,k,opacity)

def scale_motion(a,b,t):
    return Motion(interp(a.x,b.x,t),interp(a.y,b.y,t),
                  interp(a.k,b.k,t),interp(a.opacity,b.opacity,t))

def support(delta,curvature=0.):
    # Derivative zero lies inside this interval only for a very abrupt reversal.
    return int(math.ceil(abs(delta)*.5+abs(curvature)*.25-1.e-5))

@lru_cache(maxsize=256)
def stroke_kernel(dx,dy,cx=0.,cy=0.):
    """Integrate a shutter into a small translation kernel.

    dx,dy are endpoint differences in output pixels. cx,cy are the quadratic
    coefficients, for times from -1/2 to 1/2. Store the negative offsets because
    OpenCV's linear filter correlates its kernel.
    """
    ux=support(dx,cx)
    uy=support(dy,cy)
    n=max(32,int(math.ceil((abs(dx)+abs(dy)+abs(cx)+abs(cy))*4.)))
    s=(np.arange(n,dtype='float64')+.5)/n-.5
    x=np.clip(ux-s*(dx+s*cx),0.,2*ux)
    y=np.clip(uy-s*(dy+s*cy),0.,2*uy)
    i=np.floor(x).astype('int32')
    j=np.floor(y).astype('int32')
    rx=x-i
    ry=y-j
    h=np.zeros((2*uy+2,2*ux+2),dtype='float32')
    for ix,u in ((i,1.-rx),(i+1,rx)):
        for iy,v in ((j,1.-ry),(j+1,ry)):
            np.add.at(h,(iy,ix),u*v)
    h=np.ascontiguousarray(h[:-1,:-1])
    h/=h.sum()
    return h

def weights(dx,dy,cx=0.,cy=0.,limit=34.):
    length=math.hypot(dx,dy)+.5*math.hypot(cx,cy)
    if length<.56:return None
    scale=min(1.,limit/length)
    q=tuple(round(z*scale,3) for z in (dx,dy,cx,cy))
    return stroke_kernel(*q)

def include(bounds,pg):
    x,y,X,Y=bounds
    return X>0. and x<pg.width and y<pg.height and Y>0.

def expose(pg,data,bounds,dx=0.,dy=0.,cx=0.,cy=0.,alpha=1.,max_width=40.):
    """Raster only the visible piece plus its exposure apron. Output stays premultiplied."""
    if alpha<=.001:return
    q=pg.rate
    kernel=weights(dx*q,dy*q,cx*q,cy*q,max_width*q)
    if kernel is None:
        if alpha>=.999:
            data(pg,0.,0.)
            return
        pad_x,pad_y=2,2
    else:
        pad_x,pad_y=kernel.shape[1]+2,kernel.shape[0]+2
    x,y,X,Y=bounds
    ix=max(-pad_x,math.floor(x*q)-pad_x)
    iy=max(-pad_y,math.floor(y*q)-pad_y)
    w=min(pg.w+pad_x,math.ceil(X*q)+pad_x)-ix
    h=min(pg.h+pad_y,math.ceil(Y*q)+pad_y)-iy
    if w<1 or h<1:return
    plate=Page(w/q,h/q,q)
    data(plate,-ix/q,-iy/q)
    m=plate.ready()
    if kernel is not None:
        m=cv2.filter2D(m,-1,kernel,borderType=cv2.BORDER_CONSTANT)
    pg.paste(m,ix/q,iy/q,alpha)

def travel(pg,t,at,draw,bounds,exposure=.32,*,maximum=38.,sample=None):
    """Planar group with its own exposure. Off-center scaling can follow one local anchor."""
    home=at(t)
    if home.opacity<=.001:return home
    if sample is None:
        x,y,X,Y=bounds
        sample=((x+X)*.5,(y+Y)*.5)
    u,v=home.map(*sample)
    x,y=at(t-.5*exposure).map(*sample)
    X,Y=at(t+.5*exposure).map(*sample)
    def content(plate,left,top):
        with plate.group(home.x+left,home.y+top,home.k):draw(plate)
    expose(pg,content,home.box(bounds),X-x,Y-y,2.*(x+X-2.*u),2.*(y+Y-2.*v),
           home.opacity,maximum)
    return home

def static_motion(pg,place,draw,bounds,dx,dy,exposure=.34):
    return travel(pg,0.,lambda t:place.moved(t*dx,t*dy),draw,bounds,exposure)
