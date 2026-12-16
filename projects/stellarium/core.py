"""Real-time optical bench for Stellarium. Internal light is linear HDR, transfer after bloom."""
from design import *
from state import LAST_BEAD
import moderngl as gl
import argparse,subprocess as sp
from time import perf_counter as clock
from PIL import Image,ImageDraw,ImageFont
VERT="""#version 430
out vec2 uv;
void main(){
    uv=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(uv*2.-1.,0.,1.);
}"""
def put(program,**items):
    for k,v in items.items():
        if k in program:
            program[k].value=tuple(float(i)for i in v) if isinstance(v,(tuple,list,np.ndarray)) else v
def save(image,path):
    im=Image.fromarray(np.ascontiguousarray(image))
    im.save(path,quality=95,subsampling=0)
    print(path.name,im.size,flush=True)
class Stage:
    def __init__(self,width=768,look=1):
        budget(ROOT)
        self.w,self.h=width,width*9//16
        self.size=self.w,self.h
        self.look=look
        self.gl=gl.create_standalone_context(require=430)
        self.gl.disable(gl.BLEND|gl.CULL_FACE|gl.DEPTH_TEST)
        self.textures={}
        self.programs={}
        self.raw=self.buffer('raw',self.size,'f2')
        self.air=self.buffer('air',(self.w//2,self.h//2),'f2')
        self.graded=self.buffer('graded',self.size,'f1')
        self.integrated=self.buffer('integrated',self.size,'f2')
        self.compile('emission','film.glsl',['hdr'],'EMISSION')
        self.compile('print','film.glsl',['hdr','air'],'PRINT')
        self.compile('accum','film.glsl',['frame'],'ACCUM')
        self.meta={}
        self.point={}
        self.files=None
        self.cels={}
    def buffer(self,key,sz,kind):
        tex=self.gl.texture(sz,4,dtype=kind)
        tex.repeat_x=tex.repeat_y=False
        self.textures[key]=tex
        return self.gl.framebuffer(color_attachments=[tex])
    def texture(self,name,array,tile=False,mips=True):
        a=np.ascontiguousarray(array)
        t=self.gl.texture((a.shape[1],a.shape[0]),1 if a.ndim==2 else a.shape[2],a.tobytes(),alignment=1)
        if mips:t.build_mipmaps()
        else:t.filter=gl.LINEAR,gl.LINEAR
        t.repeat_x=t.repeat_y=tile
        self.textures[name]=t
        return t
    def compile(self,key,file,slots=(),define=''):
        lines=['#version 430']
        if define:lines+=['#define '+define]
        source=(ROOT/file).read_text('utf8')
        for x in source.splitlines():
            if x.startswith('#include '):
                relative=x.split('"')[1]
                target=(ROOT/relative).resolve()
                if not target.is_relative_to(ROOT):raise ValueError(relative)
                source=source.replace(x,target.read_text('utf8'))
        lines.extend([(ROOT/'lens.glsl').read_text('utf8'),source])
        prog=self.gl.program(vertex_shader=VERT,fragment_shader='\n'.join(lines))
        vao=self.gl.vertex_array(prog,[])
        for i,k in enumerate(slots):
            if k in prog:prog[k].value=i
        self.programs[key]=prog,vao,slots
        return prog
    def pass_(self,key,framebuffer,t,bindings=(),**params):
        prog,vao,slots=self.programs[key]
        framebuffer.use()
        for i,k in enumerate(bindings):self.textures[k].use(i)
        put(prog,size=self.size,time=float(t),look=self.look,**params)
        vao.render(gl.TRIANGLES,vertices=3)
    def layer(self,i):
        j=i&1
        name='cel'+str(j)
        if self.cels.get(j)!=i:
            if name in self.textures:self.textures[name].write(self.files[i].tobytes())
            else:self.texture(name,self.files[i],mips=False)
            self.cels[j]=i
        return name
    def darkroom(self,t,bleed=.25,iso=1.,density=.77,grains=1.):
        self.pass_('emission',self.air,t,['raw'])
        self.textures['air'].build_mipmaps()
        self.pass_('print',self.graded,t,['raw','air'],bleed=bleed,iso=iso,density=density,grains=grains)
        return self.graded
    def load_letters(self,key='v1',weight=485,serif=False):
        if key in self.meta:return self.meta[key]
        with resources(key,weight,serif) as assets:
            for n in ('first','second','final'):
                self.texture(n+key,assets[n])
            self.meta[key]=json.loads(str(assets['geo']))
        return self.meta[key]
    def wall(self,t,vehicle=None):
        self.load_letters()
        if 'project' not in self.programs:
            self.compile('project','project.glsl',['plaster','tooth','wear','pattern','aperture'])
            for name,file in [('plaster','Diffuse'),('tooth','nor_gl'),('wear','Rough')]:
                im=cv.imread(str(A/(file+'.jpg')))
                self.texture(name,cv.cvtColor(im,cv.COLOR_BGR2RGB),True)
        step=15.25
        optical=getattr(self,'optical',0)
        source='firstv1'
        sense=0.
        if optical and optical<5:
            import aperture
            source='aperture'+str(optical)
            if source not in self.textures:self.texture(source,aperture.atlas(optical))
            sense=float(aperture.phase(t+25.))
        self.pass_('project',self.raw,t,['plaster','tooth','wear','firstv1',source],pitch=step,
             variation=optical,apertureTime=sense,
             firstHole=(960.-24.*step,540.),lastHole=(960.-7.*step,540.),
             inside=int(vehicle is not None),**(vehicle or {}))
        if vehicle is not None:return self.raw
        return self.darkroom(t,.46,1.05,1.21,.86)
    def clips(self):
        if self.files is None:
            self.files=np.load(C/'dallas.npy',mmap_mode='r')
            self.track=json.loads((C/'dallas.json').read_text('utf8'))
            self.f0=self.track[0]['frame']
            arr=self.texture('field',np.load(C/'streamers.npy'),True,False)
            arr.repeat_y=False
    def eclipse(self,t):
        self.clips()
        if 'eclipse' not in self.programs:
            self.compile('eclipse','totality.glsl',['diskA','diskB','plume','letters'])
        key='v3' if self.look==3 else 'v4' if self.look==4 else 'v5' if self.look==5 else 'v1'
        geo=self.load_letters(key,438 if self.look==4 else 378 if self.look==5 else 535,self.look==3)
        v=g.ramp(t,4.2,5.32)
        source=g.mix(130.93,121.29,v)-.93*g.step(t,5.28,7.99)
        sample=np.clip(source*30000./1001.-self.f0,0.,len(self.track)-1.001)
        i=int(sample);f=float(sample-i)
        light=(1.-g.ramp(t,4.567,LAST_BEAD))**1.08
        self.pass_('eclipse',self.raw,t,[self.layer(i),self.layer(i+1),'field','final'+key],
               fitA=self.track[i]['disc'],fitB=self.track[i+1]['disc'],fraction=f,letterO=geo['sun'],
               relief=1.,bloom=light)
        return self.darkroom(t,.47,1.05,1.26,.74)
    def sky_load(self):
        if 'sky' in self.textures:return
        if not (C/'clouds.png').exists():
            img=cv.imread(str(A/'cloud_layers.hdr'),cv.IMREAD_UNCHANGED)
            data=np.uint8(np.clip(np.maximum(img,0.)**.41*(255./(6.**.41)),0,255))
            cv.imwrite(str(C/'clouds.png'),data,[cv.IMWRITE_PNG_COMPRESSION,2])
        img=cv.imread(str(C/'clouds.png'))
        cloud=self.texture('sky',cv.cvtColor(img,cv.COLOR_BGR2RGB),True)
        cloud.repeat_y=False
        if 'plaster' not in self.textures:
            self.texture('plaster',cv.cvtColor(cv.imread(str(A/'Diffuse.jpg')),cv.COLOR_BGR2RGB),True)
    def city(self,t):
        self.load_letters()
        self.sky_load()
        if 'city' not in self.programs:
            self.compile('city','city.glsl',['clouds','phrase','stone'])
        down=g.arrival(t,2.351,3.291,2.43)
        up=g.ramp(t,3.701,4.234)
        angle=(1.-down)*3.676-.64+.31*(t-3.31)+up*.72
        lens=exp((1.-down)*log(49.)+up*log(279.))*841.
        h=radians(64.9)
        optical=getattr(self,'optical',0)
        extent=.54-.49*g.ramp(t,2.44,4.23)
        if optical and optical<5:
            import aperture
            extent=aperture.passage(25.+t)[0]*(1.87 if optical==2 else 1.)
            h=radians(64.724)
        v=radians(-60.)
        sun=(cos(v)*cos(h),sin(v)*cos(h),sin(h))
        focus=(g.mix(-130.,-185.,g.ramp(t,2.76,3.94))*down**2.*(1.-up)-505.*up-18.*(1.-down),-9.*down-65.*up)
        self.pass_('city',self.raw,t,['sky','secondv1','plaster'],sunlight=sun,angle=angle,lens=lens,altitude=h,
                   focus=focus,ellipse=extent,variation=optical,samplingOffset=getattr(self,'offset',(0.,0.)),dim=.28+.64*g.ramp(t,2.52,4.24),
                   reading=down,reveal=up,doll=g.ramp(t,2.37,4.19),gleam=.19*(1.-down)**2+1.13*up**2)
        return self.darkroom(t,.49,1.08,1.33,.68)
    def frame(self,t):
        return self.wall(t) if t<2.35 else self.city(t) if t<4.234 else self.eclipse(t)
    def read(self,fbo):
        return np.frombuffer(fbo.read(components=3,alignment=1),'uint8').reshape((self.h,self.w,3))
    def expose(self,times):
        if len(times)==1:return self.read(self.frame(times[0]))
        self.integrated.clear()
        n=len(times)
        # Centred, rotated low-discrepancy offsets avoid a single diagonal
        # in the high-contrast building silhouettes and moving slats.
        offsets=[((slot+.5)*.754877666%1.,(slot+.5)*.569840296%1.)for slot in range(n)]
        dx,dy=map(lambda a:sum(a)/n,zip(*offsets))
        for slot,t in enumerate(times):
            ox,oy=offsets[slot]
            self.offset=(ox-dx,oy-dy)
            self.gl.disable(gl.BLEND)
            self.frame(t)
            self.gl.enable(gl.BLEND)
            self.gl.blend_equation=gl.FUNC_ADD
            self.gl.blend_func=gl.ONE,gl.ONE
            self.pass_('accum',self.integrated,t,['graded'],total=1./len(times))
        self.gl.disable(gl.BLEND)
        self.offset=(0.,0.)
        return self.read(self.integrated)
def pose(stage,t,key):
    budget(ROOT)
    image=stage.read(stage.frame(t))
    name=V/f'{key}-{round(t*100):04}.png'
    save(image,name)
    return image
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=768)
    p.add_argument('--key',default='lens')
    p.add_argument('--at',nargs='+',type=float,required=True)
    p.add_argument('--look',type=int,default=1)
    o=p.parse_args()
    stage=Stage(o.width,o.look)
    for t in o.at:pose(stage,t,o.key)

