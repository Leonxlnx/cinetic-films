from text import *
import moderngl as gl
import argparse
from time import perf_counter as clock
TRI="""#version 430
out vec2 uv;
void main(){
    uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
def put(p,**uniforms):
    for k,v in uniforms.items():
        if k not in p:continue
        if isinstance(v,np.ndarray)and v.ndim>1:p[k].write(np.ascontiguousarray(v.T,dtype='f4'))
        else:p[k].value=tuple(float(i)for i in v)if isinstance(v,(tuple,list,np.ndarray))else v
def source(file):
    s=(ROOT/file).read_text('utf8')
    for line in s.splitlines():
        if line.startswith('#include '):
            s=s.replace(line,(ROOT/line.split('"')[1]).read_text('utf8'))
    return s
class Studio:
    def __init__(self,width=960,samples=4):
        budget(ROOT)
        self.w,self.h=width,width*9//16
        self.sz=self.w,self.h
        self.gl=gl.create_standalone_context(require=430)
        self.gl.disable(gl.BLEND|gl.CULL_FACE|gl.DEPTH_TEST)
        self.ms=self.gl.simple_framebuffer(self.sz,components=4,samples=samples,dtype='f2')
        self.textures={}
        self.programs={}
        self.image=self.buffer('picture')
        self.output=self.buffer('preview','f1')
        self.compile('flat','look.glsl',('img',))
    def buffer(self,key,dtype='f2',size=None):
        t=self.gl.texture(size or self.sz,4,dtype=dtype)
        t.repeat_x=t.repeat_y=False
        self.textures[key]=t
        return self.gl.framebuffer(color_attachments=[t])
    def texture(self,key,arr,aniso=4,mips=True):
        a=np.ascontiguousarray(arr)
        c=a.shape[2] if a.ndim==3 else 1
        t=self.gl.texture((a.shape[1],a.shape[0]),c,a,alignment=1)
        if mips:t.build_mipmaps()
        t.repeat_x=t.repeat_y=False
        if aniso>1:t.anisotropy=aniso
        self.textures[key]=t
        return t
    def compile(self,key,file,slots=(),defines='',vertex=None,buffers=(),index_buffer=None):
        frag='#version 430\n'+defines+'\n'+source(file)
        prog=self.gl.program(vertex_shader=TRI if vertex is None else '#version 430\n'+defines+'\n'+source(vertex),fragment_shader=frag)
        vao=self.gl.vertex_array(prog,buffers,index_buffer=index_buffer)
        for i,k in enumerate(slots):
            if k in prog:prog[k].value=i
        self.programs[key]=prog,vao
        return prog,vao
    def draw(self,key,dst,textures=(),n=3,**fields):
        dst.use()
        p,v=self.programs[key]
        for j,k in enumerate(textures):self.textures[k].use(j)
        put(p,size=self.sz,**fields)
        if n>0:v.render(gl.TRIANGLES,vertices=n)
        else:v.render(gl.TRIANGLES)
    def finish(self,s=1.):
        self.gl.disable(gl.BLEND|gl.DEPTH_TEST)
        self.gl.copy_framebuffer(self.image,self.ms)
        if getattr(self,'exposing',False):return self.image
        self.draw('flat',self.output,('picture',),clipHeight=float(s))
        return self.output
    def expose(self,times):
        if 'sum'in self.programs:
            self.integrated.clear(0.,0.,0.,0.)
        else:
            # Keep white paper invariant as the number of exposures changes.
            self.integrated=self.buffer('sum','f4')
            self.compile('sum','accumulate.glsl',('img',))
            self.integrated.clear(0.,0.,0.,0.)
        self.exposing=True
        for t in times:
            self.frame(float(t))
            self.gl.enable(gl.BLEND)
            self.gl.blend_func=gl.ONE,gl.ONE
            self.draw('sum',self.integrated,('picture',),strength=1./len(times))
            self.gl.disable(gl.BLEND)
        self.exposing=False
        self.draw('flat',self.output,('sum',))
        return self.output.read(components=3,alignment=1)
    def frame(self,t):
        raise NotImplementedError
    def still(self,t):
        budget(ROOT)
        f=self.frame(float(t))
        return np.frombuffer(f.read(components=3,alignment=1),np.uint8).reshape((self.h,self.w,3))
def args(description='Writing Tools study'):
    p=argparse.ArgumentParser(description)
    p.add_argument('--width',type=int,default=944)
    p.add_argument('--at',type=float,nargs='+',default=[0.])
    p.add_argument('--look',type=int,default=0)
    p.add_argument('--key',default='study')
    return p.parse_args()
def check(scene,opt):
    start=clock()
    for t in opt.at:
        frame=scene.still(t)
        show(V/f'{opt.key}-{round(t*100):04}.png',frame)
    print(f'{len(opt.at)} poses in {clock()-start:.3f}s')

