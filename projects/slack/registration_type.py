"""Two matching pieces of type on the moving trim.

The two fonts are different. Positions and apertures are measured separately,
then the intermediate glyf outlines are reconstructed as signed distances.
A single local transform remains in use from source to destination.
"""
from studio import *
from membrane import RGB,BYTE,cv2,clamp

def signed(g,w,h,margin=9):
    s=sk.Surface(w+margin*2,h+margin*2)
    c=s.getCanvas();c.clear(sk.ColorBLACK)
    c.translate(margin,margin);c.scale(w/g.w,h/g.h)
    g.draw(c,0.,0.,WHITE,'left','top')
    a=BYTE(np.asarray(s.makeImageSnapshot())[:,:,0]>128)
    df=cv2.distanceTransform(a,cv2.DIST_L2,5)-cv2.distanceTransform(1-a,cv2.DIST_L2,5)
    return cv2.GaussianBlur(df,(0,0),.78)

class Counterspace:
    def __init__(self,a,b,h=281):
        self.src=a;self.dst=b
        self.pad=9
        self.h=h
        ratio=.5*(a.w/a.h+b.w/b.h)
        self.w=round(self.h*ratio)
        self.d0=signed(a,self.w,self.h,self.pad)
        self.d1=signed(b,self.w,self.h,self.pad)
    def draw(self,c,cx,cy,wi,he,tone,t,dpi=1.):
        if t<.003 or t>.997:
            l=self.src if t<.003 else self.dst
            with save(c,cx,cy,wi/l.w,zy=he/l.h):
                l.draw(c,0.,0.,tone)
            return
        f=t
        data=self.d0*(1.-f)+self.d1*f
        zx=wi/self.w;zy=he/self.h
        ink=clamp(.5+data*(.5*dpi*(zx+zy)))
        out=np.empty((*data.shape,4),BYTE)
        out[:,:,:3]=rgb(tone)
        out[:,:,3]=BYTE(ink*255.+.5)
        image=sk.Image.fromarray(out,colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kUnpremul_AlphaType,copy=True)
        rw=wi+2*self.pad*zx
        rh=he+2*self.pad*zy
        dst=sk.Rect.MakeXYWH(cx-rw*.5,cy-rh*.5,rw,rh)
        c.drawImageRect(image,dst,sk.SamplingOptions(sk.FilterMode.kLinear))

class Transfer:
    def __init__(self,a,b,letters):
        self.a=a.pick(letters)
        self.b=b.pick(letters)
        self.seq=[]
        ia=a.text.index(letters)
        ib=b.text.index(letters)
        for i in range(len(letters)):
            g=a.span(ia+i,ia+i+1)
            h=b.span(ib+i,ib+i+1)
            self.seq.append(Counterspace(g,h))
    def draw(self,c,x,y,wi,tone,p):
        dpi=abs(c.getTotalMatrix().getScaleX())
        for j,couple in enumerate(self.seq):
            a=couple.src;b=couple.dst
            z=wi/self.a.w; zz=wi/self.b.w
            u=ease(p,.054*j,.997-.054*(len(self.seq)-1-j))
            cx=mix((a.cx-self.a.cx)*z,(b.cx-self.b.cx)*zz,u)
            cy=mix((a.cy-self.a.cy)*z,(b.cy-self.b.cy)*zz,u)
            width=mix(a.w*z,b.w*zz,u)
            height=mix(a.h*z,b.h*zz,u)
            couple.draw(c,x+cx,y+cy,width,height,tone,u,dpi)
