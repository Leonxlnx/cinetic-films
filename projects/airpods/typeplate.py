"""Optically aligned type plates shaped with HarfBuzz and rasterized with Skia."""
from core import *
import ink
import skia as sk
if all((HERE/'source'/f).exists() for f in ('apple-white.svg','Book.ttf','Text.ttf','Semibold.ttf')):
    ink.A=HERE/'source'

VERT='''#version 430
uniform vec2 size,center;
out vec2 uv;
void main(){
    uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    vec2 p=center+(uv-.5)*size;
    gl_Position=vec4((p/vec2(1920.,1080.)-.5)*vec2(2.,-2.),0.,1.);
}'''
FRAG='''#version 430
in vec2 uv;
uniform sampler2D letters;
uniform vec3 tint;
uniform float opacity,reveal,edge;
out vec4 outColor;
void main(){
    if(any(greaterThan(uv,vec2(1.))))discard;
    float a=texture(letters,uv).r*opacity;
    float shutter=1.-smoothstep(reveal-edge,reveal+edge,uv.x);
    outColor=vec4(tint,a*shutter);
}'''

class Words:
    def __init__(self,lens):
        self.ctx=ctx=lens.ctx
        self.p=p=ctx.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.draw=ctx.vertex_array(p,[])
        self.images={}
        self.queue=[]
    def plate(self,text,k='Display',tracking=-.033):
        key=(text,k,tracking)
        if key in self.images:return self.images[key]
        z=240.
        icon=text.startswith('@')
        string=text[1:] if icon else text
        span=ink.width(string,z,k,tracking)
        margin=23
        w=math.ceil(span+(z*.96 if icon else 0)+margin*2)
        h=math.ceil(z*1.52)
        surface=sk.Surface(w,h)
        c=surface.getCanvas();c.clear(0)
        if icon:ink.svg(c,'apple-white',margin+.36*z,h*.50-z*.066,z*.721)
        ink.txt(c,string,w-margin-span*.5,h*.5,z,ink.W,k,tracking)
        img=surface.makeImageSnapshot().toarray()[:,:,3]
        tx=texture(self.ctx,Image.fromarray(np.ascontiguousarray(img)))
        self.images[key]=(tx,w/z,h/z,span/z)
        return self.images[key]
    def show(self,text,x,y,z,opacity=1.,k='Display',tracking=-.033,align=.5,tint=(1.,1.,1.),reveal=1.36,feather=.07):
        if opacity<.002 or z<.1:return
        tex,w,h,span=self.plate(text,k,tracking)
        self.queue.append((tex,dict(letters=0,center=(x+(.5-align)*span*z,y),size=(w*z,h*z),opacity=opacity,tint=tint,reveal=reveal,edge=feather)))
    def finish(self):
        if not self.queue:return
        ctx=self.ctx
        ctx.enable_only(gl.BLEND)
        ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        for tex,params in self.queue:
            tex.use(0)
            bind(self.p,**params)
            self.draw.render(vertices=3)
        self.queue.clear()
        ctx.disable(gl.BLEND)
