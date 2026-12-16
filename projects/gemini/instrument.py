"""RGB print and depth targets. One clock drives the strings and the marks."""
from typecase import *
import moderngl as gl
import time,subprocess as sp
SCREEN="""#version 430
out vec2 st;
void main(){
    vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    st=p;
    gl_Position=vec4(p*2.-1.,0.,1.);
}"""
LIB="""
const float PI=3.14159265359;
const float TAU=6.28318530718;
const vec2 FRAME=vec2(1920.,1080.);
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
vec2 turn(vec2 p,float a){return mat2(cos(a),sin(a),-sin(a),cos(a))*p;}
float hash(vec2 p){
 vec3 p3=fract(p.xyx*vec3(.1031,.1030,.0973));
 p3+=dot(p3,p3.yzx+33.33);
 return fract((p3.x+p3.y)*p3.z);
}
float noise(vec2 p){
 vec2 u=fract(p),k=floor(p);u*=u*(3.-2.*u);
 return mix(mix(hash(k),hash(k+vec2(1.,0)),u.x),mix(hash(k+vec2(0,1)),hash(k+1.),u.x),u.y);
}
float aa(float d){float w=max(.001,.669*fwidth(d));return 1.-smoothstep(-w,w,d);}
float stripe(float d,float w){return aa(abs(d)-.5*w);}
float lines(float d,float thickness,float interval){
 float w=max(.023,.66*fwidth(d));
 float a=abs(fract(d/interval+.5)-.5)*interval;
 return mix(1.-smoothstep(.5*thickness-w,.5*thickness+w,a),thickness/interval,smoothstep(.31,.836,w/interval));
}
vec3 over(vec3 color,vec4 src){return color*(1.-src.a)+src.rgb*src.a;}
"""
def configure(program,**params):
    for k,arg in params.items():
        if k not in program:continue
        if isinstance(arg,np.ndarray) and arg.ndim==2:
            program[k].write(np.ascontiguousarray(arg.T,dtype='f4'))
        else:program[k].value=arg
@cache
def glsource(p):return (D/p).read_text('utf8')
class Stage:
    def __init__(self,width=960,fine=False):
        self.w=width;self.h=width*9//16;self.size=(self.w,self.h)
        self.fine=fine
        self.ctx=ctx=gl.create_standalone_context(require=430)
        self.bank={};self.fullscreens={}
        self.color=self.target(self.size,z=True)
        self.mix=self.target(self.size)
        self.out=self.target(self.size,dtype='f1')
        self.clock=0.;self.jitter=(.0,.0);self.temporal=.0;self.grain=.0
    def program(self,filename,vert=SCREEN):
        return self.ctx.program(vertex_shader=vert,fragment_shader='#version 430\n'+('#define FINE\n' if self.fine else '')+LIB+glsource(filename))
    def target(self,size,z=False,dtype='f2'):
        tex=self.ctx.texture(size,4,dtype=dtype)
        tex.repeat_x=tex.repeat_y=False
        tex.filter=(gl.LINEAR,gl.LINEAR)
        return self.ctx.framebuffer(tex,self.ctx.depth_renderbuffer(size) if z else None)
    def texture(self,source,mip=True):
        data=np.ascontiguousarray(source)
        tex=self.ctx.texture(data.shape[1::-1],data.shape[2],data.tobytes(),dtype=('f4' if data.dtype==np.float32 else 'f1'))
        tex.repeat_x=tex.repeat_y=False
        if mip:self.mipmap(tex)
        return tex
    def mipmap(self,tex,levels=9):
        tex.build_mipmaps(0,max_level=min(levels,int(math.log2(max(tex.size)))))
        tex.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
    def use(self,p,inputs):
        for i,(name,tex) in enumerate(inputs.items()):
            if name in p:
                tex.use(location=i);p[name].value=i
    def camera(self):
        return dict(clock=self.clock,jitter=self.jitter,outputSize=self.size,temporal=self.temporal)
    def screen(self,f,program,inputs=None,additive=False,**params):
        if program not in self.fullscreens:
            p=self.program(program)
            self.fullscreens[program]=(p,self.ctx.vertex_array(p,[]))
        p,q=self.fullscreens[program]
        f.use()
        self.ctx.disable(gl.DEPTH_TEST|gl.CULL_FACE)
        if additive:
            self.ctx.enable(gl.BLEND);self.ctx.blend_func=gl.ONE,gl.ONE
        else:self.ctx.disable(gl.BLEND)
        self.use(p,inputs or {})
        configure(p,**self.camera())
        configure(p,**params)
        q.render(gl.TRIANGLES,vertices=3)
        if additive:self.ctx.disable(gl.BLEND)
    def frame(self):
        self.mix.clear()
    def start(self,t,jitter=(0.,0.)):
        self.clock=t
        self.color.clear()
        self.jitter=(jitter[0]/self.w,jitter[1]/self.h)
        self.grain=.0
    def resolve(self,weight):
        self.screen(self.mix,'sum.glsl',dict(plate=self.color.color_attachments[0]),additive=True,weight=weight)
    def read(self):
        self.screen(self.out,'finish.glsl',dict(plate=self.mix.color_attachments[0]),grain=self.grain)
        return np.frombuffer(self.out.read(components=3,alignment=1),dtype=np.uint8).reshape((self.h,self.w,3))

