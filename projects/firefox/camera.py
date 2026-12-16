"""Time in frames at 60. Camera in CSS pixels. Every pose is sampled at render time."""
from player import *
from life import *
from controls import *
from footage import DIR
from dataclasses import dataclass
from bisect import bisect_right
import json
import cv2
cv2.setNumThreads(1)

CENTER=(960,540)
CX,CY=CENTER
def sgn(x):return 1 if x>0 else -1 if x<0 else 0
def hermite(t,a,b,m,n):
    u=1-t;return u*u*(1+2*t)*a+t*t*(1+2*u)*b+t*u*(u*m-t*n)
class Rail:
    """Shape-preserving smooth velocity for linked poses, with independent axes."""
    def __init__(self,*knots,log=(),starts=None,ends=None):
        self.keys=[k[0] for k in knots]
        assert len(knots)>1 and all(a<b for a,b in zip(self.keys,self.keys[1:]))
        self.raw=[k[1:] for k in knots]
        self.log=set(log)
        self.n=len(self.raw[0])
        assert all(len(k)==self.n for k in self.raw)
        self.fields=[]
        for i,col in enumerate(zip(*self.raw)):
            pts=[math.log(f) for f in col] if i in self.log else col
            gaps=[b-a for a,b in zip(self.keys,self.keys[1:])]
            speed=[(b-a)/h for a,b,h in zip(pts,pts[1:],gaps)]
            deriv=[starts[i] if starts is not None else speed[0]]
            for a,b,da,db in zip(speed,speed[1:],gaps,gaps[1:]):
                if a*b<=1e-14:v=0.
                else:v=3*(da+db)/((2*db+da)/a+(2*da+db)/b)
                deriv.append(v)
            deriv.append(ends[i] if ends is not None else speed[-1])
            self.fields.append((pts,deriv))
    def __call__(self,t):
        if t<=self.keys[0]:return self.raw[0]
        if t>=self.keys[-1]:return self.raw[-1]
        k=bisect_right(self.keys,t)-1
        dt=self.keys[k+1]-self.keys[k]
        u=(t-self.keys[k])/dt
        vals=[]
        for i,(p,d) in enumerate(self.fields):
            z=hermite(u,p[k],p[k+1],d[k]*dt,d[k+1]*dt)
            vals.append(math.exp(z) if i in self.log else z)
        return tuple(vals)
def lens(*knots):
    return Rail(*knots,log=[2])
def mount(c,values,offset=(0,0),push=1):
    x,y,z,roll,tilt,yaw,*focus=values
    if not focus:focus=CENTER
    pose(c,(x,y),(focus[0]+offset[0],focus[1]+offset[1]),z*push,roll,tilt,yaw)
def scale_at(c,x,y):
    a=project(c,x-1,y);b=project(c,x+1,y)
    return math.hypot(b[0]-a[0],b[1]-a[1])/2
@memo(8)
def desktop_texture(w,h,shade):
    im=cv2.imread(str(ROOT/'files'/'desk.jpg'),cv2.IMREAD_COLOR)
    hh,ww=im.shape[:2]
    border=int(hh*.036)
    margin=int(ww*.036)
    im=cv2.resize(im[border:-border,margin:-margin],(w,h),interpolation=cv2.INTER_LINEAR)
    im=cv2.addWeighted(im,1-shade,np.full_like(im,[48,20,21]),shade,0)
    return sk.Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2BGRA),sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType)
def desktop(c,t=0,shade=.15):
    # The marine wallpaper, defocused well behind the window glass.
    with local(c):
        c.resetMatrix()
        c.drawImage(desktop_texture(*resolution(c),round(shade,2)),0,0)
def outer(c,w=WIDTH,h=HEIGHT,r=13):
    # Soft glass perimeter. Drawing into the clip keeps corners consistent.
    if interior(c,0,0,w,h,r+1):return
    shadow(c,0,0,w,h,r,.49,'#000519',s=.96)
    rect(c,-.52,-.52,w+1.04,h+1.04,'#F9FAFE',r,.64,.92)
    clip(c,0,0,w,h,r+.3)
def resolution(c):
    size=c.getBaseLayerSize()
    return int(size.width()),int(size.height())
@contextmanager
def plane(c,defocus=0,reduced=.50,alpha=1):
    """Render a focal plane in device space. Radius is at the delivery format."""
    if defocus<.45 and alpha>=.9999:
        with local(c):yield c
        return
    w,h=resolution(c)
    z=w/W
    reduced=lerp(1,reduced,smooth(defocus,.45,2))
    ww=max(2,round(w*reduced));hh=max(2,round(h*reduced))
    sub,sc=canvas(ww,hh)
    # Start with the visible lower plane. This keeps foreground corners clean
    # when blurring and allows an opaque, device-aligned composite.
    read=c.accessTopLayerPixels()
    opaque=read is not None and np.asarray(read).shape==(h,w)
    if opaque:
        pixels=np.asarray(read).view(np.uint8).reshape(h,w,4)
        small=cv2.resize(pixels,(ww,hh),interpolation=cv2.INTER_LINEAR)
        sc.drawImage(sk.Image.fromarray(small,sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType,copy=False),0,0)
    else:sc.clear(0)
    sc.scale(ww/w,hh/h);sc.concat(c.getTotalMatrix())
    yield sc
    blur=z*defocus*(ww/w)
    data=np.asarray(sub.makeImageSnapshot())
    if blur>.31:data=cv2.GaussianBlur(data,(0,0),blur,borderType=cv2.BORDER_REPLICATE)
    im=sk.Image.fromarray(data,sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType if opaque else sk.kPremul_AlphaType,copy=False)
    with local(c):
        c.resetMatrix()
        c.drawImageRect(im,R(0,0,w,h),LINEAR,A(Alphaf=limit(alpha)))

def tap(t,f,d=5):
    u=t-f
    return smooth(u,-1.7,.3)*(1-smooth(u,1.7,d+2))
def pluck(c,xy,t,f,style='arrow',size=1,fade=1,d=5):
    pointer(c,*xy,style,size,tap(t,f,d),op=fade)
def fingertip(c,xy,t,f,hot,press,style='hand',size=1,fade=1):
    pointer(c,*xy,style if hot else 'arrow',size,press,op=fade)
def sig(u,before=1.5,after=1.75):
    x=limit(u);v=x**before;return v/(v+(1-x)**after)
def handmove(t,a,b,start,k1,k2,end,attack=1.4,settle=1.5):
    return cubic(start,k1,k2,end,sig(stage(t,a,b),attack,settle))

# The custom Below video loops at exactly 24 beats, with one observed cut at
# beat seven. Exposure pairs from the deep-sea camera remain in order.
DIVE_ZERO=110
PARTS=(188,457)
LOOP=sum(PARTS)
HOLD=1937
def shot(t):
    return (min(int(math.floor(t+.5)),HOLD)-DIVE_ZERO)%LOOP
def source_frame(t):
    p=shot(t);return (611+p) if p<PARTS[0] else (1181+p-PARTS[0])
def source_time(t):
    return ((min(t,HOLD)-DIVE_ZERO)%LOOP)/60
@memo(5)
def stream(n):
    im=file(DIR/f'{n:04d}.jpg').makeRasterImage()
    if im is None:raise ValueError(n)
    return im
@memo(5)
def proxy(n,size):
    # Low-pass before substantial reduction into the PiP window.
    im=cv2.imread(str(DIR/f'{n:04d}.jpg'),cv2.IMREAD_REDUCED_COLOR_2 if size<=960 else cv2.IMREAD_COLOR)
    if size!=im.shape[1]:im=cv2.resize(im,(size,round(size*9/16)),interpolation=cv2.INTER_AREA)
    return sk.Image.fromarray(cv2.cvtColor(im,cv2.COLOR_BGR2BGRA),sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType)
def video(t,destination=1920):
    n=source_frame(t)
    return stream(n) if destination>1270 else proxy(n,1344 if destination>870 else 960 if destination>590 else 640 if destination>365 else 480)
def in_front(c,t,x,y,w,active=0,tooltip=0,hover=0,pressed=0,**kw):
    if w<2:return
    img=video(t,w*scale_at(c,x+w/2,y+w*9/32))
    float_window(c,img,x,y,w,t=source_time(t),ui=active,hot=hover,press=pressed,tooltip=tooltip,**kw)

@memo(1)
def measurements():
    rows=json.loads((ROOT/'refs'/'bell-track.json').read_text())
    return {f:(x,y) for f,x,y,n in rows}
def measured(t,j=4):
    p=measurements();f=source_frame(t)
    pairs=[p[i] for i in range(f-j,f+j+1) if i in p]
    return tuple(sum(values)/len(values) for values in zip(*pairs))
def clip_lens(c,rail,t,glass=True):
    mount(c,rail(t))
    if glass:outer(c)
def debug(s,tag,quality=95):
    write(s,'style/'+tag+'.jpg',quality)

