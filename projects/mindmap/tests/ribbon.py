"""Low-resolution single-thread design study, run independently of the GL renderer."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).parents[1]))
from triad import *
COLORS=np.array([[.038,.041,.046],[1.,.092,.147],[.053,.912,.429],[.08,.318,.996],[1.,.934,.074],[.075,.93,.966],[.953,.164,.875],[.998,.987,.966]],dtype='f')
def screen(band):
    r,g,b=band
    rg=np.minimum(r,g);gb=np.minimum(g,b);br=np.minimum(b,r)
    w=np.minimum(rg,b)
    l=[1.-np.maximum(np.maximum(r,g),b),r-np.maximum(rg,br),g-np.maximum(rg,gb),b-np.maximum(gb,br),rg-w,gb-w,br-w,w]
    return np.stack(l,axis=-1)@COLORS
def S(a,b,x):
    u=np.clip((x-a)/(b-a),0,1)
    return u*u*(3-2*u)
def preview(t,width=576,mode=0):
    height=width*9//16
    px=np.float32(1920/width)
    y,x=(np.mgrid[:height,:width].astype('f')+.5)*px
    x-=960.;y-=540.
    c,z,a,p,k,r,fan=generation(t)
    h=x*cos(a)+y*sin(a)
    ny=y*cos(a)-x*sin(a)
    depth=1.+p*h/960.
    yy=ny/depth/z
    u=((h/depth/z)+c-LEFT)/SPAN
    a=np.clip(u,0,1)
    smooth=a*a*(3.-2.*a)
    m=np.clip((c-LEFT)/SPAN,0,1)
    aa=px/z*.75/depth
    channels=np.zeros((3,height,width),'f')
    stars=np.zeros_like(u)
    for j in range(3):
        h=119.*(j-1)
        slope=h*6*a*(1-a)/SPAN
        d=(yy-h*smooth)/(1.+slope*slope)**.5
        drive=soft(t,27.75,28.04)
        front=mix(.15,1.,ease(t,27.81,29.58))
        wave=(u-.13)*18.7-k*.67+j*.662
        fade=S(.0,.09,a)*S(1.,.81,a)*S(front,front-.05,a)
        radius=r*fade
        for layer in range(2):
            col=(j+layer)%3
            sign=(2.*layer-1.)
            height=.78+radius*(3.52+fan*4.85)*(.12+.88*abs(np.cos(wave)))
            yy0=sign*radius*(2.+fan*5.8)*np.sin(wave)
            plane=d-yy0
            dist=abs(plane)-height
            normal=np.clip(plane/height,-1,1)
            surface=S(aa,-aa,dist)
            angle=sign*np.cos(wave)
            edge=S(aa,-aa,abs(dist)-.257)
            texture=.74+.109*normal+.184*angle-.16*(normal**2)*angle
            if mode==1:
                pitch=10.
                f=u*pitch-np.floor(u*pitch)
                shade=.61+.37*f
                texture=(.92+.08*angle)*shade
            if mode==2:
                skew=normal*.16
                f=np.mod((u+skew*.014)*68.,1.)
                texture*=.82+.18*S(.01,.17,f)
            hit=np.maximum(0.,angle)*np.exp(-abs(dist)*1.8)
            glow=.156*np.exp(-abs(dist)*1.06)
            grain=surface*texture+edge*.25+hit*.33+glow*.63
            exposure=np.clip(grain,0.,1.)
            levels=mix(.71,exposure,r)*S(-.014,.011,u)*S(front,front-.03,u)
            channels[col]=np.maximum(channels[col],levels)
            stars+=edge*.045*radius*angle
    image=screen(channels)+stars[:,:,None]
    return np.uint8(np.clip(image*255.,0.,255.))[:,:,::-1]
if __name__=='__main__':
    shots=[28.36,28.76,29.10,29.39,29.65,29.98]
    photos=[]
    for b in shots:photos.append(preview(b,512))
    cv.imwrite(str(F/'silkA.png'),np.vstack([np.hstack(photos[k:k+2]) for k in range(0,len(photos),2)]))

