"""A continuous water-carved channel in the shape of the journal's I.

Camera coordinates are right, up, forward. Geometry uses metres. The
rock walls are swept cross sections of an eroded channel. A bank is
parameterized by height and downstream distance. Reprojecting potential
light paths through both maps allows a soft sun shadow even where one
lip overhangs another. The rock has real thickness at the opening.
"""
from art import *
import moderngl as gl
import time,os
V=lambda *xyz:np.asarray(xyz,dtype='f')
def unit(a):
    return a/(np.linalg.norm(a,axis=-1,keepdims=True)+1e-8)
def remap(a,b,t):
    y=np.clip((t-a)/(b-a),0,1)
    return y*y*(3-2*y)
def camera(eye,target,hfov=75,roll=0):
    head=unit(np.array(target)-eye)
    rt=unit(np.cross(V(0,1,0),head));up=unit(np.cross(head,rt))
    a=radians(roll)
    axis=rt*cos(a)+up*sin(a)
    up=up*cos(a)-rt*sin(a)
    return dict(eye=tuple(eye),axis=tuple(axis),up=tuple(up),head=tuple(head),lens=1/tan(radians(hfov)*.5))
def path_center(y,z):
    return (1.1*np.sin(z*.406-.60)+.62*np.sin(.862*z+.76)+.32*np.sin(.51*z+1.62*y-.72)
            +.24*np.sin(1.40*z-.97*y+.61)+.105*np.sin(z*1.6+3.1*y+.07*np.sin(2.1*z)))
def erode(y,z,side):
    phi=side*1.122
    bedding=y+.28*np.sin(.55*z+phi+.22*y)+.07*np.cos(1.7*z-.43*y+phi)
    width=1.48-.55*remap(0,2.4,y)-.12*remap(4.,8.,y)
    width=width+.28*np.sin(.85*z-.47+phi)+.24*np.sin(.45*z-.88*y+phi)+.13*np.cos(.91*z+2.2*y-phi)
    # Large lateral scallops and thin outcrops.
    front=1.4*z+.78*np.sin(.7*z-1.6*y)
    shelf=.24*np.sin(front+.39*bedding+phi)+.1*np.cos(3.35*z+.82*bedding-phi)
    curl=.22*np.sin(bedding*2.9+phi-.67*z)+.115*np.sin(5.1*bedding+1.72*z+.2*phi)
    p=5.1*bedding+.68*np.sin(bedding*1.1+z*.69)+phi
    bench=.145*np.tanh(5.2*(np.sin(p)-.42))+.035*np.sin(p*2.87+1.09*z)
    seam=.019*np.sin(23*bedding+3.4*phi+.3*z)+.011*np.cos(31.3*bedding+1.12*phi-1.21*z)
    pores=.012*np.sin(6.6*z+4.1*y)*np.sin(8.7*bedding)
    opening=width+shelf+curl+bench+seam+pores
    gap=.39+np.logaddexp(0.,(opening-.39)*7.4)/7.4
    cut=(.27*np.exp(-((z-8.74)/.93)**2-((y-.28)/.56)**2)) if side<0 else 0.
    return path_center(y,z)+side*gap-cut
def river(z,height=1.15,eye_shift=0,aim_shift=0,pitch=.15,roll=0,hfov=77,look=1.46):
    def x(y,z):
        return .72*path_center(y,z)+.14*(erode(y,z,-1)+erode(y,z,1))
    eye=V(x(height,z)+eye_shift,height,z)
    target=V(x(height+pitch,z+look)+aim_shift,height+pitch,z+look)
    return camera(eye,target,hfov,roll)
Z0=-4.
Z1=38.
Y0=-.22
Y1=7.6
SUNV=(-.182,1.,.095)
def maps(q):
    nx,ny=(556,172) if q else (342,113)
    z=np.linspace(Z0,Z1,nx,dtype='f')
    y=np.linspace(Y0,Y1,ny,dtype='f')
    z,y=np.meshgrid(z,y)
    sides=np.stack([erode(y,z,s) for s in (-1,1)],axis=-1).astype('f')
    return z,y,sides
def light(pos,sides,coarse=False):
    ny,nx=sides.shape[:2]
    x,y,z=pos.transpose(2,0,1)
    l,r=np.ascontiguousarray(sides[:,:,0]),np.ascontiguousarray(sides[:,:,1])
    def trace(dx,dz,blur):
        # Track the minimum distance to an occluding bank along the path.
        hp=.052
        v=np.ones_like(y)
        tx=(z-Z0)*((nx-1)/(Z1-Z0));ty=(y-Y0)*((ny-1)/(Y1-Y0))
        for t in ((.10,.21,.38,.72,1.08,1.55,2.15,2.88,3.8,4.7,5.6,6.6,7.5) if coarse else
                  (.08,.15,.23,.33,.45,.58,.76,.96,1.17,1.40,1.66,1.95,2.28,2.64,3.,3.4,3.82,4.24,4.68,5.15,5.68,6.22,6.8,7.44)):
            a=tx+dz*t*((nx-1)/(Z1-Z0));b=ty+t*((ny-1)/(Y1-Y0))
            lo=cv.remap(l,a,b,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=-30.)
            hi=cv.remap(r,a,b,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT,borderValue=30.)
            d=np.minimum(x+dx*t-lo,hi-x-dx*t)
            v=np.minimum(v,remap(-blur*t-hp,blur*t,d))
        return v
    sun=trace(SUNV[0],SUNV[2],.013)
    # Six angular samples of reflected skylight. The nearest occluder
    # determines softness for each direction.
    sky=np.zeros_like(sun)
    for dx,dz in ((.20,.12),(-.21,-.16),(.44,-.32),(-.46,.32),(.03,.61),(-.03,-.74)):
        sky+=trace(dx,dz,.37)*(1/6.)
    return np.stack((sun,sky),axis=-1)
def tris(h,w):
    a=np.arange(h*w,dtype=np.uint32).reshape(h,w)[:-1,:-1].ravel()
    return np.stack((a,a+w,a+1,a+1,a+w,a+w+1),axis=1).ravel()
def beam_map(w=936,h=288):
    sx,_,sz=SUNV
    z,y=np.meshgrid(np.linspace(Z0-1,Z1,w,dtype='f'),np.linspace(0,Y1,h,dtype='f'))
    l=erode(y,z+sz*y,-1)-sx*y
    r=erode(y,z+sz*y,1)-sx*y
    left=np.maximum.accumulate(l[::-1],axis=0)[::-1]
    right=np.minimum.accumulate(r[::-1],axis=0)[::-1]
    return np.stack((left,right),axis=2).astype('f')
def terrain(q):
    z,y,sides=maps(q)
    pieces=[]
    for j in range(3):
        side=(-1,1,0)[j]
        if side:
            x=sides[:,:,j]
            pos=np.stack((x,y,z),axis=-1)
            dy,dz=np.gradient(pos,axis=(0,1))
            norm=unit(np.cross(dy,dz))*(-side)
        else:
            x,zz=np.meshgrid(np.linspace(-5.4,5.4,65,dtype='f'),z[0])
            yy=.009*np.sin(7*x+.25*zz)+.013*np.sin(1.3*x+2.6*zz)-.015
            pos=np.stack((x,yy,zz),axis=-1)
            dz,dx=np.gradient(pos,axis=(0,1))
            norm=unit(np.cross(dz,dx))
        illum=light(pos,sides,not q)
        tag=np.full((*pos.shape[:2],1),float(side),np.float32)
        pieces.append((np.concatenate((pos,norm,illum,tag),axis=-1).astype('f'),tris(*pos.shape[:2])))
    return pieces
def rock_atlas(size=1024):
    # This is a material swatch, taken from bare rock off the lit flank.
    tex=cv.imread(str(D/'walls.jpg'),cv.IMREAD_REDUCED_GRAYSCALE_2)
    if tex is None:raise FileNotFoundError(D/'walls.jpg')
    h,w=tex.shape
    crop=tex[round(h*.28):round(h*.48),round(w*.59):round(w*.723)]
    def mirror(a):return np.vstack([np.hstack([a,a[:,::-1]]),np.hstack([a[::-1],a[::-1,::-1]])])
    def residue(img,scale):
        q=img.astype('f')
        return q-cv.GaussianBlur(q,(0,0),scale)
    photo=cv.resize(mirror(residue(crop,14.)),(size,size),interpolation=cv.INTER_CUBIC)
    rng=np.random.default_rng(1257)
    def noise(h,w):
        im=rng.normal(size=(h,w)).astype('f')
        return cv.resize(mirror(im),(size,size),interpolation=cv.INTER_CUBIC)
    wear=noise(37,13)*.38+noise(107,55)*.34+noise(286,170)*.25+noise(480,452)*.20
    grain=noise(512,512)
    ribs=noise(476,9)*.39+noise(194,16)*.46+noise(84,4)*.43+noise(35,5)*.24
    return np.clip(np.stack((128+photo*7,128+wear*82,128+grain*43,128+ribs*68),axis=-1),0,255).astype('uint8')
def program(ctx,a,b):
    fragment=(HERE/b).read_text(encoding='utf-8')
    for file in ('shade.glsl','copper.glsl'):
        key='#include "'+file+'"'
        if key in fragment:fragment=fragment.replace(key,(HERE/file).read_text(encoding='utf-8'))
    return ctx.program(vertex_shader=(HERE/a).read_text(encoding='utf-8'),fragment_shader=fragment)
def send(program,kwargs):
    for k,v in kwargs.items():
        if k in program:program[k].value=v
class Canyon:
    def __init__(self,ctx,q=0):
        self.ctx=ctx
        self.q=q
        self.p=p=program(ctx,'wall.vert','wall.frag')
        self.pieces=[]
        self.p['stone']=6
        self.p['portal']=7
        field=beam_map()
        self.windows=ctx.texture(field.shape[1::-1],2,field,dtype='f4')
        self.windows.repeat_x=False;self.windows.repeat_y=False
        self.windows.filter=(gl.LINEAR,gl.LINEAR)
        self.txt=ctx.texture((1024,1024),4,rock_atlas())
        self.txt.build_mipmaps()
        self.txt.anisotropy=4 if q else 2
        for vertices,idx in terrain(q):
            mesh=ctx.vertex_array(p,[(ctx.buffer(vertices),'3f 3f 2f 1f','vertex','normal','illum','bank')],ctx.buffer(idx))
            self.pieces.append(mesh)
    def draw(self,fb,cam,clock=0,style=0.,shaft=1.,exposure=1.,**extras):
        ctx=self.ctx
        fb.use();fb.clear(.995,.56,.16,1.)
        ctx.enable_only(gl.DEPTH_TEST)
        ctx.depth_func='<='
        self.txt.use(6);self.windows.use(7)
        send(self.p,{**cam,'style':style,'shaft':shaft,'exposure':exposure,'clock':clock,'sun_vector':SUNV,**extras})
        for mesh in self.pieces:mesh.render()
        ctx.enable_only(gl.NOTHING)
class Check:
    def __init__(self,w=768,q=0):
        self.w=w;self.h=w*9//16
        self.ctx=ctx=gl.create_standalone_context(require=430)
        self.fb=ctx.framebuffer([ctx.texture((self.w,self.h),4)],ctx.depth_renderbuffer((self.w,self.h)))
        self.valley=Canyon(ctx,q)
    def photo(self,cam,**extras):
        guard.budget(PROJECT)
        self.valley.draw(self.fb,cam,**extras)
        return np.frombuffer(self.fb.read(components=3,alignment=1),np.uint8).reshape((self.h,self.w,3))[::-1].copy()
if __name__=='__main__':
    t=time.monotonic()
    stage=Check(640)
    print('initialization',time.monotonic()-t)
    picks=[.4,2.5,4.1,7.6,9.2,12.3,15.,18.7,21.5,25.]
    rows=[]
    for v,z in enumerate(picks):
        frame=stage.photo(river(z,pitch=.39))
        cv.putText(frame,str(z),(18,28),0,.68,(250,238,226),1,16)
        rows.append(frame)
    encode(S/'plates.jpg',np.vstack([np.hstack(rows[k:k+2]) for k in range(0,len(rows),2)]))
    print('time',time.monotonic()-t)
