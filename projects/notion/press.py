"""The paper stage. Left handed art coordinates: +Y down the page, +Z toward the viewer.
All silhouettes, paper folds, printed marks and meshes are generated in this project.
"""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(2)
import moderngl as gl
from ink import *
from dataclasses import dataclass
from contextlib import contextmanager
BONE=0xFFFAEA
INK=0x161C1F
INK2=0x233336
SUN=0xFFBB23
PERSIMMON=0xFD4C36
LAKE=0x167FBE
SAGE=0x8FA684
FIR=0x26584C

def v(*p):return np.array(p,dtype='f4')
def unit(a):return a/np.maximum(np.linalg.norm(a,axis=-1,keepdims=True),1e-8)
def remap(t,keys):
    if t<keys[0][0]:return keys[0][1]
    for (a,x),(b,y) in zip(keys,keys[1:]):
        if t<=b:return mix(x,y,ramp(t,a,b))
    return keys[-1][1]
def affine(x=0,y=0,z=0,s=1,rx=0,ry=0,rz=0):
    a=np.eye(4,dtype='f4')
    a[:3,:3]=mat(rx,ry,rz)*s
    a[:3,3]=(x,y,z)
    return a
def xf3(q,m):
    return np.asarray(q,dtype='f4')@m[:3,:3].T+m[:3,3]
@lru_cache(None)
def grid_uv(nx,ny):
    u,w=np.meshgrid(np.linspace(0,1,nx+1,dtype='f4'),np.linspace(0,1,ny+1,dtype='f4'))
    return np.stack((u,w),axis=-1)
@lru_cache(None)
def triangles(nx,ny):
    idx=np.arange((nx+1)*(ny+1),dtype=np.int32).reshape(ny+1,nx+1)
    return np.stack((idx[:-1,:-1],idx[:-1,1:],idx[1:,:-1],
                        idx[1:,:-1],idx[:-1,1:],idx[1:,1:]),-1).ravel()
@dataclass
class Print:
    name:str
    w:float
    h:float
    texture:object
    def dispose(self):self.texture.release()

VS="""#version 430
in vec3 point;
in vec2 uv0;
in vec4 dye;
in vec2 size0;
uniform mat3 R;
uniform vec3 center;
uniform vec3 lens;
uniform vec2 light;
uniform bool shadow;
uniform vec2 jitter;
out vec3 world;
out vec2 uv;
out vec2 local;
flat out vec2 marks;
out vec4 color;
out vec3 projected;
out float Z;
void main(){
    world=point;
    uv=uv0;
    local=uv0*abs(size0);
    marks=sign(size0);
    color=dye;
    vec3 p=world-center;
    vec3 q=R*p;
    projected=vec3((p.xy+p.z*light)*lens.z+.5,.5-p.z/8000.);
    Z=q.z;
    float d=lens.y-q.z;
    gl_Position=shadow ? vec4(projected*2.-1.,1.) : vec4(q.xy*vec2(2.,3.55555556)*lens.y/lens.x,1.0005*d-16.,d);
    if(!shadow)gl_Position.xy+=jitter*d;
}"""
FS="""#version 430
in vec3 world;
in vec2 uv;
in vec2 local;
flat in vec2 marks;
in vec4 color;
in vec3 projected;
in float Z;
uniform sampler2D plate;
uniform sampler2D chart;
uniform sampler2D rag;
uniform vec3 lens;
uniform vec2 light;
uniform vec4 effect;
uniform vec2 gate;
uniform bool shadow;
layout(location=0) out vec4 paint;
layout(location=1) out vec4 depth;
vec2 vogel(int i) {
    float a=2.39996323*float(i),r=sqrt(float(i)+.5);
    return vec2(cos(a),sin(a))*r;
}
float hash(vec2 p){return fract(52.982*.131*fract(dot(p,vec2(.06711056,.00583715)))*7.63359);}
float block(vec3 p,float bias,vec2 slope){
    float t=lens.z;
    float s=1./float(textureSize(chart,0).x);
    float angle=hash(gl_FragCoord.xy)*6.2831853;
    float h=max(0.,(p.z-texture(chart,p.xy).r)*8000.-bias);
    float hits=step(.02,h);
    mat2 rnd=mat2(cos(angle),-sin(angle),sin(angle),cos(angle));
    for(int i=1;i<=13;i++){
        vec2 o=rnd*vogel(i)*(.0212*(s+6.6*t)*float(i)*float(i)*.56);
        float a=(p.z+clamp(dot(o,slope),-.006,.006)-texture(chart,p.xy+o).r)*8000.-bias;
        if(a>0.){h+=a;hits+=1.;}
    }
    if(hits==0.)return 0.;
    h/=hits;
    float radius=clamp(h*.215,1.0,65.)*t+.8*s;
    mat2 shift=mat2(cos(angle),-sin(angle),sin(angle),cos(angle));
    float ao=0.;
    const int N=SAMPLES;
    for(int i=0;i<N;i++){
        vec2 q=p.xy+shift*vogel(i)*(radius*inversesqrt(float(N)));
        float delta=(p.z+clamp(dot(q-p.xy,slope),-.006,.006)-texture(chart,q).r)*8000.-bias;
        ao+=smoothstep(0.,min(1.5,.45*h),delta)*(0.86+0.55*exp2(-.049*abs(delta)));
    }
    return ao/float(N);
}
void main(){
    vec4 ink=texture(plate,uv);
    float opacity=ink.a*color.a;
    if(marks.y<0.)opacity*=clamp(.5+(.25-abs(uv.x-.5))/max(.0001,fwidth(uv.x)),0.,1.);
    vec3 dx=dFdx(world),dy=dFdy(world);
    vec3 N=normalize(cross(dx,dy));
    if(N.z<-.01)N=-N;
    if(shadow) { if(opacity<.42) discard;return; }
    if(opacity<.025)discard;
    vec3 col=clamp(ink.rgb/max(.001,ink.a),0.,1.)*color.rgb;
    if(marks.x<0. && !gl_FrontFacing)col=mix(col,vec3(.995,.967,.904),.93);
    if(effect.z>0.) {
        vec2 paper=local*.00155+vec2(.121,.239);
        vec3 grain=(texture(rag,paper).rgb-.5)*.8;
        float g=dot(grain,vec3(.143,.052,.120));
        vec3 L=normalize(vec3(-light,1.));
        float dotNL=dot(N,L);
        vec2 grad=vec2(dFdx(ink.a),dFdy(ink.a));
        float edge=dot(grad,normalize(light));
        float di=dotNL-L.z;
        float tone=1.+di*.33-.10*max(0.,-dotNL);
        vec3 sx=dFdx(projected),sy=dFdy(projected);
        float det=sx.x*sy.y-sx.y*sy.x;
        vec2 slope=abs(det)>1.e-12 ? vec2(sx.z*sy.y-sx.y*sy.z,sx.x*sy.z-sx.z*sy.x)/det : vec2(0.);
        float b=1.7+min(12.,length(slope)*8000./float(textureSize(chart,0).x));
        float occ=block(projected,b,slope);
        vec2 gatePos=gl_FragCoord.xy/gate-.5;
        vec3 ambient=vec3(1.,.998,.99)-(.04*dot(gatePos,gatePos)+.034*dot(gatePos,light));
        vec3 shade=vec3(1.)-vec3(.276,.245,.21)*occ;
        vec3 grainColor=vec3(g)*(.42+.66*col);
        vec3 lit=col*(tone*ambient*shade)+grainColor+vec3(edge*.125);
        col=mix(col,lit,effect.z);
    }
    paint=vec4(clamp(col,0.,1.),opacity);
    float coc=clamp(0.5+effect.x*(Z-effect.y)/lens.x,.0,1.);
    depth=vec4(vec3(coc),opacity);
}
"""
BLIT="""#version 430
out vec2 uv;
void main() {
    uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
OPTICS="""#version 430
in vec2 uv;
layout(location=0) out vec4 pixel;
uniform sampler2D art;
uniform sampler2D depth;
uniform float gain;
uniform float gate;
float radius(vec2 p){return (texture(depth,p).r-.5)*gate*.022;}
void main() {
    vec3 base=texture(art,uv).rgb;
    float f=radius(uv);float r=abs(f);
    vec3 col=base;
    vec2 px=1./vec2(textureSize(art,0));
    if(r>.5){
        float w=1.;
        vec2 dir=vec2(.0,1.);
        const int M=DOF;
        for(int i=0;i<M;i++) {
            dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
            float l=r*sqrt((float(i)+.5)/float(M));
            vec2 p=uv+px*dir*l;
            float d=radius(p);
            float e=smoothstep(l*.62-1.,l*.62+.65,abs(d));
            if(f>d)e=1.;
            col+=texture(art,p).rgb*e;w+=e;
        }
        col/=w;
    }
    pixel=vec4(col*gain,gain);
}"""

def rag():
    """Deterministic, tileable cotton, a few light and dark individual strands."""
    cache=HERE/'cache'/'rag.png'
    if cache.exists():return cv.imread(str(cache))
    n=1024
    rng=np.random.default_rng(7)
    def noise(s):
        a=rng.standard_normal((n,n),dtype='f4')
        if s:
            a=cv.GaussianBlur(np.pad(a,64,'wrap'),(0,0),s)[64:-64,64:-64]
        return a/(a.std()+1.e-6)
    fiber=np.zeros((n,n),dtype='f4')
    for _ in range(12000):
        x,y=rng.integers(0,n,2)
        dx,dy=rng.normal(0,4.,2).astype(int)
        cv.line(fiber,(x,y),(x+dx,y+dy),float(rng.uniform(-1,1)),1)
    fiber=cv.GaussianBlur(fiber,(3,3),.52)
    grains=np.stack((.65*noise(.51)+.38*noise(1.15),.75*noise(3.2)+.55*noise(12),fiber*4.5),-1)
    out=np.clip(grains*42+127,0,255).astype('u1')
    cv.imwrite(str(cache),out)
    return out

class Press:
    def __init__(self,width=960,high=False):
        self.w=width;self.h=round(width*9/16);self.high=high
        ctx=self.ctx=gl.create_standalone_context(require=430)
        self.program=pr=ctx.program(vertex_shader=VS,fragment_shader=FS.replace("SAMPLES",str(36 if high else 16)))
        self.fx=fx=ctx.program(vertex_shader=BLIT,fragment_shader=OPTICS.replace("DOF",str(32 if high else 12)))
        self.vbo=ctx.buffer(reserve=4*1024*1024,dynamic=True)
        self.vao=ctx.vertex_array(pr,[(self.vbo,'3f 2f 4f 2f','point','uv0','dye','size0')])
        self.full=ctx.vertex_array(fx,[])
        size=(self.w,self.h)
        self.sh=ctx.depth_texture((2304,2304) if high else (1280,1280))
        self.sh.compare_func=''
        self.sh.filter=(gl.NEAREST,gl.NEAREST)
        self.depth=ctx.framebuffer(depth_attachment=self.sh)
        self.rgb=ctx.texture(size,4)
        self.coc=ctx.texture(size,1)
        self.fbo=ctx.framebuffer([self.rgb,self.coc],ctx.depth_renderbuffer(size))
        self.accum=ctx.texture(size,4,dtype='f2')
        self.out=ctx.framebuffer([self.accum])
        self.resolved=ctx.framebuffer([ctx.texture(size,4)])
        self.paper=ctx.texture((1024,1024),3,rag().tobytes())
        self.paper.build_mipmaps()
        for tx in [self.rgb,self.coc,self.sh]:
            tx.repeat_x=tx.repeat_y=False
        pr['gate']=(self.w,self.h)
        pr['jitter']=(0.,0.)
        pr['plate']=0;pr['chart']=1;pr['rag']=2
        fx['art']=3;fx['depth']=4;fx['gate']=float(self.w)
        self.registry={}
        self.solid=self.plate('_',4,4,lambda c:c.clear(0xffffffff),scale=1)
        self.start()
    def start(self):
        self.ops=[];self.M=affine();self.paper_reverses=False
        self.order=0
        self.cam()
    def cam(self,x=0.,y=0.,z=0.,span=1920,rx=0.,ry=0.,rz=0.,focus=0.,aperture=.85,focal=1.8,
          sun=(.36,.52),background=BONE,coverage=1.65):
        p=self.program
        p['center']=(x,y,z)
        p['lens']=(span,span*focal,1./(span*coverage))
        p['R'].write(mat(rx,ry,rz).astype('f4').tobytes())
        p['light']=sun
        self.focus=(aperture,focus)
        self.bg=tuple(k/255. for k in rgb(background))
    @contextmanager
    def group(self,x=0.,y=0.,z=0.,s=1.,rx=0.,ry=0.,rz=0.,M=None):
        old=self.M
        self.M=self.M@(affine(x,y,z,s,rx,ry,rz) if M is None else M)
        try:yield self
        finally:self.M=old
    def point(self,x=0,y=0,z=0):return xf3(v(x,y,z),self.M)
    def local(self,point):return xf3(np.asarray(point,dtype="f4"),np.linalg.inv(self.M))
    def plate(self,key,w,h,draw,scale=1.,refresh=False):
        reg=self.registry
        if key in reg and not refresh:return reg[key]
        iw,ih=int(ceil(w*scale)),int(ceil(h*scale))
        surf=sk.Surface(iw,ih);c=surf.getCanvas()
        c.clear(0);c.scale(iw/w,ih/h)
        draw(c)
        ar=surf.makeImageSnapshot().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
        # Keep premultiplied pigments until the post-filter sample to protect translucent edges.
        if key in reg and reg[key].texture.size==(iw,ih):
            p=reg[key];p.texture.write(ar)
        else:
            if key in reg: reg[key].dispose()
            tx=self.ctx.texture((iw,ih),4,ar)
            tx.repeat_x=tx.repeat_y=False
            p=reg[key]=Print(key,w,h,tx)
        p.texture.build_mipmaps()
        p.texture.anisotropy=4
        return p
    def mesh(self,points,plate=None,color=W,o=1.,cast=True,lit=1.,uv=None,order=None,back=False,ribbon=False,surface=None):
        if o<.002:return
        p=plate or self.solid
        ny,nx=points.shape[0]-1,points.shape[1]-1
        verts=np.empty(((nx+1)*(ny+1),11),dtype='f4')
        verts[:,:3]=xf3(points.reshape(-1,3),self.M)
        verts[:,3:5]=(uv if uv is not None else grid_uv(nx,ny)).reshape(-1,2)
        verts[:,5:8]=tuple(c/255 for c in rgb(color))
        verts[:,8]=o
        verts[:,9:11]=(p.w,p.h) if plate else (np.linalg.norm(points[0,0]-points[0,-1]),np.linalg.norm(points[0,0]-points[-1,0]))
        if surface is not None:verts[:,9:11]=surface
        if back or self.paper_reverses:verts[:,9]*=-1.
        if ribbon:verts[:,10]=-np.maximum(verts[:,10],1.)
        self.ops.append((verts[triangles(nx,ny)],p.texture,cast,lit,float(np.mean(verts[:,2])) if order is None else order))
    def card(self,p,x=0.,y=0.,z=0.,w=None,h=None,anchor=(.5,.5),**kw):
        if w is None:w=p.w
        if h is None:h=p.h*w/p.w if p else w
        X=x-w*anchor[0];Y=y-h*anchor[1]
        q=v([[X,Y,z],[X+w,Y,z]],[[X,Y+h,z],[X+w,Y+h,z]])
        self.mesh(q,p,**kw)
    def line(self,a,width,col=INK,**kw):
        a=np.asarray(a,'f4')
        d=np.gradient(a,axis=0)
        n=unit(np.stack((d[:,1],-d[:,0],d[:,2]*0),axis=-1))
        z=n*width
        self.mesh(np.stack((a-z,a+z),axis=1),color=col,ribbon=True,**kw)
    def expose(self,gain=1.,clear=True,jitter=(0.,0.)):
        ctx=self.ctx;p=self.program
        p['jitter']=(jitter[0]*2/self.w,jitter[1]*2/self.h)
        ops=sorted(self.ops,key=lambda e:e[-1])
        a=np.concatenate([q[0] for q in ops],axis=0)
        if a.nbytes>self.vbo.size:self.vbo.orphan(a.nbytes*2)
        self.vbo.write(a)
        self.paper.use(2)
        ctx.enable_only(gl.DEPTH_TEST)
        ctx.depth_func='<='
        ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        for shadow in [True,False]:
            p['shadow']=shadow
            if shadow:
                self.depth.use();self.depth.clear(depth=1.)
            else:
                ctx.enable(gl.BLEND)
                self.sh.use(1)
                self.fbo.use();self.fbo.clear(*self.bg,1.,depth=1.)
            first=0;last=None;flag=None
            for verts,tx,casts,lit,_ in ops:
                if not shadow or casts:
                    if tx is not last:tx.use(0);last=tx
                    if flag!=lit:p['effect']=(*self.focus,lit,0.);flag=lit
                    self.vao.render(gl.TRIANGLES,vertices=len(verts),first=first)
                first+=len(verts)
        self.rgb.use(3);self.coc.use(4)
        ctx.enable_only(gl.BLEND)
        ctx.blend_func=gl.ONE,gl.ONE
        self.out.use()
        if clear:self.out.clear(0.,0.,0.,0.)
        self.fx['gain']=gain
        self.full.render(gl.TRIANGLES,vertices=3)
    def read(self):
        self.ctx.copy_framebuffer(self.resolved,self.out)
        return np.frombuffer(self.resolved.read(components=3,alignment=1),dtype='u1').reshape(self.h,self.w,3)
    def release(self):
        for p in self.registry.values():p.dispose()
        self.registry.clear()
        self.ctx.release()

