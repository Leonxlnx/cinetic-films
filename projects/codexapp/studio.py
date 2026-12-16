"""Single-clock, sampleable GL instrument for the Codex film."""
from base import *
from math import *
import numpy as np
from PIL import Image,ImageDraw,ImageFont
import moderngl as gl
import argparse

W,HGT=1920,1080
WHITE=(.973,.98,1.)
INK=(.051,.059,.084)
VERT="""
void main(){
    gl_Position=vec4(vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2))*2.-1.,0.,1.);
}"""
RESOLVE="""
uniform sampler2D frame;
uniform float gain;
uniform vec2 taps;
out vec4 outPixel;
void main(){
    vec2 p=gl_FragCoord.xy/size;
    vec2 s=taps*.351;
    vec3 a=texture(frame,p+s).rgb+texture(frame,p-s).rgb
          +texture(frame,p+s*vec2(1.,-1.)).rgb+texture(frame,p+s*vec2(-1.,1.)).rgb;
    outPixel=vec4(.25*a*gain,1.);
}"""
FLAT="""
uniform sampler2D frame;
out vec4 outPixel;
void main(){
   vec2 p=gl_FragCoord.xy/size;
   vec3 c=max(vec3(.0),texture(frame,p).rgb);
   c=pow(c,vec3(1./2.2));
   c+=.0032*(hash(gl_FragCoord.xy)-.5);
   outPixel=vec4(c,1.);
}"""

def fade(x):return min(1.,max(.0,x))
def ramp(x,a,b):return fade((x-a)/(b-a))
def mix(a,b,x):return a+(b-a)*x
def ease(t,a,b,p=2.):
    x=ramp(t,a,b)
    return x**p/max(1.e-10,x**p+(1.-x)**p)
def smooth(t,a,b):
    x=ramp(t,a,b)
    return x*x*(3.-2.*x)
def gauss(t,peak,w):return exp(-((t-peak)/w)**2)
def R(x=0.,y=0.,z=0.):
    a,b,c=radians(x),radians(y),radians(z)
    i,j,k=cos(a),cos(b),cos(c)
    l,m,n=sin(a),sin(b),sin(c)
    return np.array([[k,-n,0],[n,k,0],[0,0,1]])@np.array([[j,0,m],[0,1,0],[-m,0,j]])@np.array([[1,0,0],[0,i,-l],[0,l,i]],'f4')
def bind(p,values):
    for k,v in values.items():
        if k not in p:continue
        u=p[k]
        if isinstance(v,np.ndarray):
            if v.ndim==2:u.write(np.ascontiguousarray(v.T,dtype='f4'))
            else:u.value=tuple(float(i)for i in v)
        elif isinstance(v,(tuple,list)):u.value=tuple(float(i)for i in v)
        elif isinstance(v,(int,np.integer)):u.value=int(v)
        else:u.value=float(v)
def pose(k=1.,radius=398.,x=960.,y=540.,rot=(-13.,16.,-16.),n=6,spin=-.38,focus=.27,shine=-2.,night=.0,gesture=(.0,.0,.0,.0),model=1,finish=1,wave=.0,base=.0,bump=.0,contact=(.0,.0,.0,.0)):
    return dict(pos=(x,y,radius,n),act=(k,wave,base,bump),feel=gesture,opts=(spin,focus,shine,night),model=model,finish=finish,turn=R(*rot),touchAt=contact)
def rect(x,y,w,h):return x,y,x+w,y+h
def mesh(nx,ny):
    x=np.arange(nx+1)/nx
    y=np.arange(ny+1)/ny
    points=np.stack(np.meshgrid(x,y),axis=2).reshape(-1,2).astype('f4')
    a=np.arange((nx+1)*(ny+1)).reshape(ny+1,nx+1)[:-1,:-1].ravel()
    j=np.c_[a,a+nx+1,a+1,a+nx+1,a+nx+2,a+1].astype('i4')
    return points,j
def source(k):
    body=(H/k).read_text('utf8').lstrip('\ufeff')
    if k=='facet.glsl':body=body.replace('#include "needle.glsl"',source('needle.glsl'))
    return body

class Lens:
    def __init__(self,width=768,scale=1.15,detail=1):
        assert width%16==0 and 160<=width<=1920
        self.gl=g=gl.create_standalone_context(require=430)
        self.w=width
        self.h=width*9//16
        self.size=self.w,self.h
        self.render_size=tuple(round(q*scale) for q in self.size)
        assert np.prod(self.render_size)<4150000
        self.alloc=0
        self.units={}
        self.programs={}
        self.common='#version 430\n'+source('common.glsl')
        self.image=self.buffer('image',self.render_size,'f2',4,True)
        self.integrated=self.buffer('sum',self.size,'f4')
        self.output=self.buffer('out',self.size,'f1')
        self.caster=self.buffer('castMap',(768,768),'f2',2,True)
        self.compile('field',source('field.glsl'))
        self.compile('resolve',RESOLVE)
        self.compile('flat',FLAT)
        u,v=mesh(*[(44,24),(72,38),(112,64)][detail])
        self.alloc+=u.nbytes+v.nbytes
        geo=[(g.buffer(u),'2f','grid')]
        idx=g.buffer(v)
        self.geo,self.idx=geo,idx
        self.compile('cast',source('cast.glsl'),source('facet.vert'),geo,idx)
        self.compile('face',source('facet.glsl'),source('facet.vert'),geo,idx)
        g.disable(gl.CULL_FACE|gl.DEPTH_TEST|gl.BLEND)
        self.now=0.
        self.jitter=(.0,.0)
        self.window=(0.,0.,1920.,1080.)
        print('GL',g.info['GL_RENDERER'],'buffers',round(self.alloc/2**20,2),'MiB',flush=True)
    def buffer(self,key,size,dtype,n=4,depth=False):
        tx=self.gl.texture(size,n,dtype=dtype)
        tx.repeat_x=tx.repeat_y=False
        self.units[key]=tx
        if key=='image':
            db=self.gl.depth_texture(size)
            db.compare_func=''
            db.repeat_x=db.repeat_y=False
            db.filter=(gl.NEAREST,gl.NEAREST)
            self.units['trueDepth']=db
        else:
            db=self.gl.depth_renderbuffer(size) if depth else None
        self.alloc+=int(size[0]*size[1])*(n*int(dtype[1])+(4 if depth else 0))
        return self.gl.framebuffer(color_attachments=[tx],depth_attachment=db)
    def compile(self,key,frag,vert=VERT,graph=(),index=None):
        p=self.gl.program(vertex_shader=self.common+'\n'+vert,fragment_shader=self.common+'\n'+frag)
        self.programs[key]=p,self.gl.vertex_array(p,list(graph),index_buffer=index)
    def use(self,key,dst,textures=(),**kwargs):
        dst.use()
        p,v=self.programs[key]
        bind(p,dict(size=dst.size,time=self.now,crop=self.window,jitter=self.jitter))
        if kwargs:bind(p,kwargs)
        if 'needle'in p:p['needle'].value=getattr(self,'needle',(.0,.0,.0,.0))
        for i,k in enumerate(textures):
            tex=self.units[k] if isinstance(k,str)else k[1]
            tex.use(i)
            name=k if isinstance(k,str) else k[0]
            if name in p:p[name].value=i
        return v
    def full(self,key,dst,textures=(),**kwargs):
        self.use(key,dst,textures,**kwargs).render(gl.TRIANGLES,vertices=3)
    def shadow(self,fields):
        g=self.gl
        g.disable(gl.BLEND)
        g.enable(gl.DEPTH_TEST)
        self.caster.clear(0.,0.,0.,0.,depth=1.)
        self.use('cast',self.caster,castOnly=1,**fields).render(gl.TRIANGLES,instances=int(fields['pos'][3])*2)
        g.disable(gl.DEPTH_TEST)
        self.units['castMap'].build_mipmaps(0,7)
    def crystal(self,fields,field=True):
        self.shadow(fields)
        if field:self.full('field',self.image,('castMap',),**fields)
        self.gl.enable(gl.DEPTH_TEST)
        self.use('face',self.image,('castMap',),castOnly=0,**fields).render(gl.TRIANGLES,instances=int(fields['pos'][3])*2)
        self.gl.disable(gl.DEPTH_TEST)
    def clear(self,ink=WHITE):
        self.image.clear(*(x**2.2 for x in ink),1.,depth=1.)
        self.gl.disable(gl.BLEND|gl.DEPTH_TEST)
    def stage(self,t):
        self.clear()
        self.crystal(self.fields)
    def frame(self,instants):
        g=self.gl
        self.integrated.clear(.0,.0,.0,.0)
        count=len(instants)
        for i,t in enumerate(instants):
            a=2.399963*i
            r=.41*sqrt((i+.5)/count)*1920/self.render_size[0] if count>1 else .0
            self.jitter=(r*cos(a),r*sin(a))
            self.now=t
            self.window=(0.,0.,1920.,1080.)
            self.stage(t)
            g.disable(gl.DEPTH_TEST)
            g.enable(gl.BLEND)
            g.blend_func=gl.ONE,gl.ONE
            self.full('resolve',self.integrated,(('frame',self.units['image']),),gain=1./count,taps=(1./self.render_size[0],1./self.render_size[1]))
            g.disable(gl.BLEND)
        self.full('flat',self.output,(('frame',self.units['sum']),))
        return self.output.read(components=3,alignment=1)

def font(px,weight='Text'):
    return ImageFont.truetype(str(H.parent/'assets'/(weight+'.ttf')),px)
def sheet(scene,items,key,cols=3,kind='mark'):
    w,h=scene.size
    out=Image.new('RGB',(w*cols,(h+20)*ceil(len(items)/cols)),(31,32,36))
    pen=ImageDraw.Draw(out)
    start=time.perf_counter()
    for i,rec in enumerate(items):
        room()
        label,fields=rec
        if kind=='mark':
            scene.fields=fields
            times=[.46]
        else:times=fields
        img=Image.frombytes('RGB',scene.size,scene.frame(times))
        x,y=i%cols*w,i//cols*(h+20)
        out.paste(img,(x,y))
        pen.text((x+10,y+h+2),label,fill='white',font=font(12))
    out.save(V/(key+'.png'))
    print(key,len(items),'poses in',round(time.perf_counter()-start,3),'s',flush=True)
def poses(look):
    if look==1:
        return [(f'{m}     {k}',pose(k,model=m,rot=(-14*k,18*k,-20*k),radius=403.,finish=1))for m in range(4)for k in (.0,.58,1.)]
    if look==2:
        return [(f'{m} / {f}',pose(1.,model=m,finish=f,spin=-.04,night=float(f==2),n=7))for m in range(3)for f in range(3)]
    if look==3:
        return [(f'{m} / {f}',pose(1.,model=m,finish=f,spin=.18,n=6,radius=934.,x=1088.,y=640.,rot=(47.,26.,-8.)))for m in range(3)for f in range(3)]
    raise ValueError(look)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=448)
    p.add_argument('--look',type=int,nargs='+',default=[1,2,3])
    p.add_argument('--key',default='light')
    args=p.parse_args()
    scene=Lens(args.width,1.35)
    for k in args.look:sheet(scene,poses(k),args.key+str(k))
