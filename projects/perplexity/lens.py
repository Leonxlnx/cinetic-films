"""A spectral soap-film shader. GPU under the shared gate, no windows."""
from machine import *
import numpy as np
from PIL import Image
import moderngl as gl
import time,math
from functools import lru_cache

def illuminant():
    # Smooth analytic CIE 1931 observer approximation, equalised white
    # under a daylight-temperature illuminant. Integrate both polarisations.
    w=np.arange(381.,781.,4.)
    def g(mu,l,r):
        return np.exp(-.5*((w-mu)*np.where(w<mu,l,r))**2)
    x=1.056*g(599.8,.0264,.0323)+.362*g(442,.0624,.0374)-.065*g(501.1,.049,.0382)
    y=.821*g(568.8,.0213,.0247)+.286*g(530.9,.0613,.0322)
    z=1.217*g(437,.0845,.0278)+.681*g(459,.0385,.0725)
    spect=np.stack([x,y,z],axis=1)@np.array([[3.2406,-.9689,.0557],[-1.5372,1.8758,-.2040],[-.4986,.0415,1.057]])
    white=1/(np.expm1(14387800/(w*6504))*(w/560)**5)
    spect*=white[:,None]
    return w,spect/spect.sum(0)

@lru_cache(maxsize=1)
def spectral_lut():
    w,filter3=illuminant()
    d=np.arange(1408.)[:,None]
    # The reflected phase inverts on entry. The transmitted beam returns
    # from the wet-air boundary, adding the optical path 2*n*d*cos(theta).
    n=1.324+3000/w**2
    table=[]
    for c in np.linspace(.0005,1,96):
        cos1=np.sqrt(1-(1-c*c)/n**2)
        Rs=((c-n*cos1)/(c+n*cos1))**2
        Rp=((n*c-cos1)/(n*c+cos1))**2
        phase=4*np.sin(2*np.pi*d*(n*cos1/w))**2
        R=.5*(Rs*phase/((1-Rs)**2+Rs*phase)+Rp*phase/((1-Rp)**2+Rp*phase))
        table.append(np.maximum(0,R@filter3))
    return np.ascontiguousarray(table,dtype='f2')

def flow(seed=707):
    # Periodic stream functions differentiated by a quarter turn.
    # Low and high frequency fields in RG and BA.
    rng=np.random.default_rng(seed)
    N=512
    y,x=np.ogrid[:N,:N]
    y=np.fft.fftfreq(N)[:,None]*N;x=np.fft.fftfreq(N)[None,:]*N
    rad=x*x+y*y
    def layer(low,high,expo):
        spec=np.fft.fft2(rng.normal(size=rad.shape))
        env=(rad+low**2)**(-.5*expo)*np.exp(-.5*rad/high**2)*(1-np.exp(-rad/low**2))
        v=np.stack([np.fft.ifft2(1j*u*env*spec).real for u in (-y,x)],axis=2)
        return v/(np.std(v)*2**.5)
    a=layer(2.5,8,2.4)
    b=layer(3.2,38,2.65)
    return np.ascontiguousarray(np.concatenate([a,b],axis=2),dtype='f2')

class Camera:
    def __init__(self):
        if not (os.environ.get('CINETIC_JOB_CAPPED')=='yes' or 'perplexity' in [p.name.split('-')[0] for p in (P.parent.parent/'work'/'queue').glob('*perplexity*.job')]):
            import queue_run
            if 'perplexity' not in [n for n,s,t in queue_run.snapshot() if s=='running']:
                raise RuntimeError("Run under projects/queue_run.py perplexity.")
        self.ctx=c=gl.create_standalone_context(require=330)
        print(c.info['GL_RENDERER'],c.info['GL_VERSION'],flush=True)
        self.spectral=c.texture((1408,96),3,spectral_lut().tobytes(),dtype="f2")
        self.spectral.repeat_x=False
        self.spectral.repeat_y=False
        self.field=c.texture((512,512),4,flow().tobytes(),dtype="f2")
        self.field.build_mipmaps()
        self.random=c.texture((512,512),2,np.random.default_rng(42).integers(0,256,(512,512,2),dtype='u1').tobytes())
        self.random.build_mipmaps()
        self.res=None
        self.reload()
    def reload(self):
        c=self.ctx
        self.prg=pr=c.program(vertex_shader="""#version 330
        void main(){
            vec2 p=vec2((gl_VertexID==1)?3.0:-1.0,(gl_VertexID==2)?3.0:-1.0);
            gl_Position=vec4(p,0.,1.);
        }""",fragment_shader=(P/'bubble.frag').read_text(encoding="utf-8-sig"))
        self.va=c.vertex_array(pr,[])
        for i,(name,tex) in enumerate(zip(['spectrum','field','rng'],[self.spectral,self.field,self.random])):
            if name in pr:
                tex.use(location=i);pr[name].value=i
    def expose(self,w=1920,h=1080,cx=960,cy=540,r=420,t=2.,grain=.68,
               shift=0.,powr=1.,light=0.,pop=0.,pose=0.,model=0.,lod=0.,mode=0):
        c=self.ctx; pr=self.prg
        if self.res!=(w,h):
            if self.res:
                self.fb.release();self.out.release()
            self.out=c.texture((w,h),4,dtype='f1')
            self.fb=c.framebuffer([self.out])
            self.res=(w,h)
        self.fb.use()
        for k,v in dict(res=(w,h),center=(cx,cy),radius=r,t=t,shift=shift,
                        powr=powr,light=light,grain=grain,pop=pop,pose=pose,model=model,lod=lod,mode=mode).items():
            if k in pr:pr[k].value=v
        self.va.render(mode=gl.TRIANGLES,vertices=3)
        return np.frombuffer(self.fb.read(components=4,alignment=4),np.uint8).reshape(h,w,4)

def stills():
    a=Camera()
    settings=[
          dict(t=1.4),
          dict(t=4.1),
          dict(t=4.9,cx=770,cy=1280,r=1265,pose=.24),
          dict(t=2.8,cx=1420,cy=785,r=806,shift=-88,light=.18),
          dict(t=3.6,cx=1060,cy=470,r=460,shift=112),
          dict(t=2.,cx=960,cy=535,r=403,shift=-12,light=.05,model=1.)]
    dest=Image.new("RGB",(1760,1485))
    for k,kw in enumerate(settings):
        st=time.monotonic()
        rgb=a.expose(**kw)
        im=Image.fromarray(rgb).convert('RGB')
        print(k,float(time.monotonic()-st),rgb.mean(axis=(0,1)),flush=True)
        im.save('proofs/render-%d.jpg'%k,quality=96,subsampling=0)
        dest.paste(im.resize((880,495),Image.Resampling.LANCZOS),(k%2*880,k//2*495))
    dest.save("proofs/first-light.jpg",quality=95,subsampling=0)
if __name__=="__main__":stills()
