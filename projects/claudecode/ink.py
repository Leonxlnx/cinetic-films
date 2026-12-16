"""Local native canvas. Batch projective vector masks, with an optional 2D exposure."""
from artwork import *
import moderngl as gl
import struct
from typing import NamedTuple

FULL=(0,0,W,H)
DOF_NONE=(0,1,540,0)
BLACK=(0.,0.,0.)

class TipExposure(NamedTuple):
    """Signed motion of the two ends of a stroke in its local x axis."""
    first:float
    last:float

class InkMotion(NamedTuple):
    """Translation at the origin and separate rates across the two axes."""
    dx:float
    dy:float
    grow_x:float
    grow_y:float

    def at(self,x,y):
        return self.dx+x*self.grow_x,self.dy+y*self.grow_y

    def bounds(self,x,y,w,h):
        a,b=self.at(x,y)
        return abs(a)+abs(self.grow_x)*w*.5,abs(b)+abs(self.grow_y)*h*.5

    @classmethod
    def exposure(cls,path,t,span):
        # A part can grow along the text baseline while the bar itself narrows.
        x,y,w,h=path(t)
        vx,vy,dw,dh=movement(path,t,span)
        kx,ky=dw/w,dh/h
        return cls(vx-x*kx,vy-y*ky,kx,ky)

@dataclass(frozen=True)
class StageExposure:
    """Positions on the paper at the beginning and end of an exposure.

    The point in the final display is held fixed. Map it back through each
    alternate camera, then forward into the sharp image in the middle.
    """
    path:object
    frame:float
    span:float=.32
    light:float=.0

    @staticmethod
    def basis(p):
        return np.asarray((p.a,p.b,p.p),dtype='f8')

    @lru_cache(maxsize=256)
    def matrices(self):
        centre=self.basis(self.path(self.frame))
        def image(q):
            pose=self.basis(self.path(q))
            terms=np.linalg.solve(pose,centre)
            return tuple(float(v) for v in terms.flat)
        half=.5*self.span
        return image(self.frame-half),image(self.frame+half)

    def variation(self,x,y):
        def cast(m):
            h=m[2]*x+m[5]*y+m[8]
            return (m[0]*x+m[3]*y+m[6])/h,(m[1]*x+m[4]*y+m[7])/h
        a,b=map(cast,self.matrices())
        return a[0]-b[0],a[1]-b[1]

SHOULDER=(.89,.989,.215)
def program(context,v,f,params=''):
    def code(file):
        material=(ROOT/'gl'/file).read_text(encoding='utf8').replace('/*params*/',params)
        if '/*reflectance*/' in material:
            material=material.replace('/*reflectance*/',(ROOT/'gl'/'shoulder.glsl').read_text(encoding='utf8'))
        return material
    shader=context.program(vertex_shader=code(v+'.vert'),fragment_shader=code(f+'.frag'))
    if 'uShoulder' in shader:shader['uShoulder']=SHOULDER
    return shader

class Canvas:
    def __init__(self,width=1920,atlas=None):
        guard.budget(ROOT,10)
        self.w,self.h=width,width*9//16
        assert self.w*9==16*self.h
        self.shape=(self.w,self.h)
        self.res=self.w/W
        self.gl=g=gl.create_standalone_context(require=330)
        print(g.info.get('GL_RENDERER'),g.info.get('GL_VERSION'),flush=True)
        self.fbos=[]
        self.tex=[]
        for i in range(3):
            tex=g.texture(self.shape,4)
            tex.filter=gl.LINEAR,gl.LINEAR
            tex.repeat_x=tex.repeat_y=False
            target=g.framebuffer([tex])
            self.fbos.append(target)
            self.tex.append(tex)
        g.enable_only(gl.BLEND)
        g.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        self.atlas=atlas or Atlas()
        self.masks=g.texture((GX,GY),1)
        self.masks.repeat_x=self.masks.repeat_y=False
        self.masks.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        self.atlas_is_new=True
        self.bg=program(g,'flat','world')
        self.back=g.vertex_array(self.bg,[])
        self.develop=program(g,'flat','develop')
        self.exposure=g.vertex_array(self.develop,[])
        self.cut=program(g,'flat','join')
        self.joiner=g.vertex_array(self.cut,[])
        self.letter=program(g,'print','print')
        self.letter['uMasks']=0
        self.letter['uOutput']=self.shape
        # Four samples in the actual projected pixel. This aperture keeps the
        # edge response close to the terminal reference at both viewing sizes.
        self.letter['uExposure']=(1.22,2.,.075)
        self.ints=9+7*4
        self.vbo=g.buffer(reserve=4*self.ints*2048,dynamic=True)
        self.prints=g.vertex_array(self.letter,[(self.vbo,'3f 3f 3f '+'4f '*7+'/i',
            'iCenter','iX','iY','iDim','iPrint','iTint','iStyle','iClip','iTrails','iAlt')])
        self.batch=[]
        self.plane=flat
        self.frame=0
        self.current=0
        self.keep=None
        self.fbos[0].use()
        self.resolveMasks()
    def resolveMasks(self):
        atlas=self.atlas
        if self.atlas_is_new:
            self.masks.write(atlas.sheet.tobytes(),alignment=1)
            self.atlas_is_new=False
        elif atlas.edges:
            for x,y,w,h in atlas.edges:
                buf=atlas.sheet.crop((x,y,x+w,y+h)).tobytes()
                self.masks.write(buf,viewport=(x,y,w,h),alignment=1)
        else:return
        self.masks.build_mipmaps(0,4)
        atlas.edges.clear()
        self.masks.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
    def start(self,t):
        self.frame=t
        self.batch.clear()
        self.plane=flat
        self.current=0
        self.keep=None
        self.fbos[0].use()
    def use(self,plane=flat):self.plane=plane
    def world(self,base,light=None,lamp=(800,400,1170,930),grain=.009,shade=.04,slant=0):
        self.flush()
        self.bg['uBase']=rgb(base)
        self.bg['uCone']=rgb(light or base)
        self.bg['uLamp']=lamp
        self.bg['uField']=(grain,shade,slant,0.)
        self.back.render(gl.TRIANGLE_STRIP,vertices=4)
    def _add(self,sprite,x,y,w,h,color,alpha,plane=None,r=0.,outline=0.,soft=0.,blur=(0.,0.),clip=FULL,gradient=None,axis=(0.,1.)):
        if alpha<=.001 or w<=.01 or h<=.01:return
        pl=plane or self.plane
        cx=pl.raw(x,y)
        if cx[2]<=.015:return
        if len(self.batch)>=2048:self.flush()
        flag=1. if sprite else 0.
        if isinstance(blur,InkMotion):
            assert gradient is None
            flag=2. if sprite else -2.
            travel=blur.bounds(x,y,w,h)
            axis=(blur.grow_x,blur.grow_y)
            blur=blur.at(x,y)
        elif isinstance(blur,TipExposure):
            assert sprite is None
            flag=-1.
            travel=max(abs(blur[0]),abs(blur[1])),0.
        else:
            travel=abs(blur[0]),abs(blur[1])
        mx,my=2.2+soft*2.15+travel[0]*.55,2.2+soft*2.15+travel[1]*.55
        addr=sprite.rect if sprite else (0.,0.,0.,0.)
        col=rgb(color)
        alt=rgb(gradient) if gradient is not None else BLACK
        row=(*cx,*pl.a,*pl.b,w,h,mx,my,*addr,*col,clamp(alpha),flag,min(r,min(w,h)*.5),outline,soft,*clip,*blur,*axis,*alt,float(gradient is not None))
        self.batch.append(row)
    def rect(self,x,y,w,h,color,alpha=1.,**kwargs):
        self._add(None,x,y,w,h,color,alpha,**kwargs)
    def box(self,x,y,w,h,color,alpha=1.,**kwargs):
        self.rect(x+w*.5,y+h*.5,w,h,color,alpha,**kwargs)
    def dot(self,x,y,d,color,alpha=1.,**kwargs):
        self.rect(x,y,d,d,color,alpha,r=d*.5,**kwargs)
    def path(self,x,y,x1,y1,w,color,alpha=1.,plane=None,**kwargs):
        dx,dy=x1-x,y1-y
        L=hypot(dx,dy)
        if L<.001:return
        p=(plane or self.plane).basis(dx/L,dy/L,-dy/L,dx/L,(x+x1)/2,(y+y1)/2)
        self.rect(0.,0.,L,w,color,alpha,plane=p,**kwargs)
    def icon(self,name,x,y,size,color,alpha=1.,**kwargs):
        sprite=self.atlas.icon(name)
        w,h,*_=sprite.metrics(size)
        self._add(sprite,x,y,w,h,color,alpha,**kwargs)
    def type(self,text,x,y,size=76.,color=BONE,alpha=1.,font='sans',weight=460,track=-.035,align='center',resolution=None,**kwargs):
        """center, left and right refer to visible ink. baseline uses the pen origin."""
        mask=self.atlas.text(text,font,weight,track,resolution)
        w,h,dx,dy,advance=mask.metrics(size)
        if align=='baseline':x+=dx+w*.5;y+=dy+h*.5
        elif align=='left':x+=w*.5
        elif align=='right':x-=w*.5
        elif align=='base-mid':x+=dx+w*.5-advance*.5;y+=dy+h*.5
        elif align!='center':raise ValueError(align)
        self._add(mask,x,y,w,h,color,alpha,**kwargs)
        return advance
    def mono(self,text,x,y,size=48.,color=BONE,alpha=1.,weight=420,align='center',**kw):
        return self.type(text,x,y,size,color,alpha,'mono',weight,0.,align,**kw)
    def flush(self):
        if not self.batch:return
        self.resolveMasks()
        self.masks.use(0)
        data=np.asarray(self.batch,dtype='f4')
        n=len(data)
        assert data.shape==(n,self.ints),data.shape
        self.vbo.write(data.tobytes())
        self.prints.render(gl.TRIANGLE_STRIP,vertices=4,instances=n)
        self.batch.clear()
    def spare(self):
        return next(i for i in range(3) if i!=self.current and i!=self.keep)
    def store(self):
        self.flush()
        assert self.keep is None
        self.keep=self.current
        self.current=self.spare()
        self.fbos[self.current].use()
        self.plane=flat
    def join(self,kind=0,origin=(X,Y),distance=1000.,feather=18.,angle=0.,shadow=.26,lit=.16,refraction=.0,
             extra=(0.,0.,0.,0.),profile=None,motion=(.0,.0,.0,.0)):
        self.flush()
        assert self.keep!=self.current and self.keep is not None
        self.tex[self.keep].use(0)
        self.tex[self.current].use(1)
        self.current=self.spare()
        self.fbos[self.current].use()
        sh=self.cut
        sh['uPast']=0
        sh['uNew']=1
        if 'uProfile' in sh:
            (profile if profile is not None else self.masks).use(2)
            sh['uProfile']=2
        sh['uLine']=(*origin,distance,feather)
        sh['uAdvance']=motion
        sh['uType']=(kind,radians(angle),shadow,lit)
        sh['uBend']=(refraction,*extra[:3])
        self.joiner.render(gl.TRIANGLE_STRIP,vertices=4)
        self.keep=None
    def lens(self,focus=DOF_NONE,shift=(0.,0.,0.,0.),spot=(X,Y,-3.,-1.),grade=(1.,1.,1.),grain=.003,path=None):
        self.flush()
        self.tex[self.current].use(0)
        self.current=self.spare()
        self.fbos[self.current].use()
        sh=self.develop
        sh['uBase']=0
        sh['uLine']=focus
        sh['uTrail']=shift
        sh['uCentre']=spot
        sh['uGrade']=(*grade,grain)
        sh['uScale']=self.res
        sh['uProjected']=int(path is not None)
        if path is not None:
            front,back=path.matrices()
            sh['uBefore']=front
            sh['uAfter']=back
            sh['uLight']=path.light
        self.exposure.render(gl.TRIANGLE_STRIP,vertices=4)
    def shutter(self,at,t,span=.43,n=3):
        """A single exposure composed from short intervals on the same clock."""
        assert self.keep is None
        step=span/n
        for i in range(n):
            if i:self.store()
            at(t+(i+.5-.5*n)*step,step)
            if i:self.join(kind=8.,distance=1./(i+1.))
    def bytes(self):
        self.flush()
        return self.fbos[self.current].read(components=4,alignment=4)
    def image(self):
        return Image.frombytes('RGBA',self.shape,self.bytes()).convert('RGB')
    def gpu(self):
        total=GX*GY*1.333333+3*self.w*self.h*4+self.vbo.size
        total+=int(getattr(self,'spectrumBytes',0))
        total+=sum(getattr(getattr(self,key,None),'memory',0) for key in ('relief','impression'))
        print(f'{total/1e6:.2f} MB explicit GL allocations. {self.atlas.stats()}',flush=True)
        assert total<180e6,'Excess explicit graphics storage'
    def release(self):
        self.gl.release()

def board(images,name,columns=2,width=620):
    h=width*9//16
    gap=8
    stride=width+gap
    rows=(len(images)+columns-1)//columns
    out=Image.new('RGB',(columns*stride-gap,rows*(h+gap)-gap),(127,126,122))
    for k,img in enumerate(images):
        out.paste(img.resize((width,h),Image.Resampling.LANCZOS),(k%columns*stride,k//columns*(h+gap)))
    out.save(ROOT/'proof'/name,quality=95,subsampling=0)

