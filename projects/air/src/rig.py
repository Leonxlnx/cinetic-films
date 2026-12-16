"""Two forewings, two hindwings, a turned thorax, compound eyes and clubbed moving antennae."""
from common import *
import moderngl as gl

def rotmat(yaw,pitch,roll):
 a,b,c=np.radians([yaw,pitch,roll])
 ax=V((1,0,0),(0,cos(b),-sin(b)),(0,sin(b),cos(b)))
 ay=V((cos(a),0,sin(a)),(0,1,0),(-sin(a),0,cos(a)))
 az=V((cos(c),-sin(c),0),(sin(c),cos(c),0),(0,0,1))
 return az@ax@ay
def gridindices(width,height):
 m=np.arange(width*height,dtype='i4').reshape(height,width)
 a=m[:-1,:-1];b=m[:-1,1:];c=m[1:,:-1];d=m[1:,1:]
 return np.stack((a,c,b,b,c,d),axis=-1).reshape(-1,3)
def additems(items):
 v,t=[],[];off=0
 for a,b in items:
  v.append(a);t.append(b+off);off+=len(a)
 return np.concatenate(v).astype('f4'),np.concatenate(t).astype('i4')
def wings():
 w,h=79,51;grid=gridindices(w,h)
 xs,ys=np.meshgrid(np.linspace(0,1,w),np.linspace(0,1,h))
 data=np.stack([xs,ys,xs*0],axis=-1).reshape(-1,3)
 all=[]
 for lr in (1.,-1.):
  # Behind to front. The fractional alpha on a forewing edge must see the hindwing below it.
  for upper in (0.,1.):
   vd=np.concatenate([data,np.broadcast_to([lr,upper,upper],data.shape)],-1)
   all.append((vd,grid))
 return additems(all)
def lathe(profile,pivot=(0.,0.,0.),segments=32):
 pp=np.array(profile)
 theta=np.linspace(0,tau,segments)[None,:]
 y,r=pp[:,0:1],pp[:,1:2]
 x=r*np.cos(theta)
 z=r*np.sin(theta)
 points=np.stack((x,y+np.zeros_like(x),z),axis=-1)
 if pp.shape[1]>=3:points[:,:,0]+=pp[:,2:3]
 if pp.shape[1]>=4:points[:,:,2]+=pp[:,3:4]
 points+=pivot
 norm=unit(np.cross(np.gradient(points,axis=0),np.gradient(points,axis=1)))
 if norm[len(pp)//2,0,0]<0:norm=-norm
 return np.concatenate((points,norm),axis=-1).reshape(-1,6),gridindices(segments,len(pp))
def sphere(center,r):
 return lathe([(1.01*r*sin(t),max(.00008,r*cos(t))) for t in np.linspace(-pi/2,pi/2,16)],center,24)
def body():
 abdomen=lathe([(-.33,.002),(-.32,.014),(-.29,.0195),(-.276,.0205),(-.274,.0191),(-.252,.022),(-.229,.0229),(-.226,.022),(-.191,.0252),(-.187,.0238),(-.145,.026),(-.141,.024),(-.111,.027),(-.086,.024),(-.06,.023),(-.038,.017)])
 thorax=lathe([(-.081,.011),(-.059,.024),(-.037,.032),(-.011,.036),(.026,.037),(.058,.034),(.076,.03),(.083,.017),(.099,.024),(.116,.018),(.123,.002)])
 head=lathe([(.083,.016),(.091,.027),(.106,.037),(.122,.032),(.133,.025),(.145,.013),(.148,.003)])
 return additems([abdomen,thorax,head])
def eyes():
 return additems([sphere((a*.0245,.113,.013),.0186) for a in [-1,1]])
def antennae():
 items=[]
 for lr in [-1,1]:
  p=[]
  for t in np.linspace(0,1,36):
   r=.00234+.00087*(1.-t)+.002*exp(-((t-.97)/.051)**2)
   x=lr*(.012+.204*t-.056*t**3)
   p.append((.124+t*.388,r,x,.01+.067*sin(2.56*t)))
  items.append(lathe(p,segments=8))
 return additems(items)
@dataclass
class Fly:
 x:float=.50
 y:float=.50
 span:float=.54
 angle:float=11.
 roll:float=0.
 yaw:float=0.
 pitch:float=0.
 depth:float=0.
 drive:float=0.
 lag:float=0.
 color:int=0
 defocus:float=0.
 coat:float=0.
 opacity:float=1.
 saturation:float=1.
 def assign(self,p,ratio):
  p['track'].value=(float(self.x-.5),float((.5-self.y)/ratio),float(self.span*.5))
  p['cursor'].value=(self.depth,0.,0.)
  p['fold'].value=(radians(self.angle),self.drive,self.lag)
  p['rot'].write(rotmat(self.yaw,self.pitch,self.roll).T.astype('f4').tobytes())
  p['pigment']=float(self.color);p['coat']=float(self.coat)
  p['softness']=float(self.defocus);p['saturation']=float(self.saturation)
 def cast(self,ratio):
  return (self.x-.5+.017*self.span,(.5-self.y)/ratio-.134*self.span,.44*self.span)
def xyz(s):
 return tuple(int(s[i:i+2],16)/255. for i in [0,2,4]) if isinstance(s,str) else tuple(s)
class Wings:
 def __init__(self,width=1920,height=1080,ctx=None,samples=1):
  self.ctx=ctx or gl.create_standalone_context(require=330)
  self.ctx.gc_mode='auto'
  ctx=self.ctx
  self.size=(int(width),int(height));self.ratio=width/height
  self.p=ctx.program(vertex_shader=(src/'morpho.vert').read_text(),fragment_shader=(src/'morpho.frag').read_text())
  self.paper=ctx.program(vertex_shader=(src/'field.vert').read_text(),fragment_shader=(src/'studio.frag').read_text())
  self.bg=ctx.vertex_array(self.paper,[])
  self.shapes=[]
  p=self.p
  for i,obj in [(0,wings()),(2,body()),(4,eyes()),(5,antennae())]:
   v,f=obj
   vao=ctx.vertex_array(p,[(ctx.buffer(v.astype('f4')),'3f 3f','point','attrib')],ctx.buffer(f.astype('i4')))
   self.shapes.append((i,vao))
  self.skins=[]
  for i,k in enumerate(['hind','fore']):
   q=Image.open(assets/f'wing{i}.png')
   t=ctx.texture(q.size,4,q.tobytes());t.build_mipmaps();t.repeat_x=t.repeat_y=False
   t.anisotropy=min(4.,ctx.max_anisotropy)
   self.skins.append(t);p[k]=i+5
  self.texture=ctx.texture(self.size,4);self.texture.repeat_x=self.texture.repeat_y=False
  self.samples=samples
  if samples>1:
   self.screen=ctx.framebuffer([self.texture])
   self.target=ctx.framebuffer([ctx.renderbuffer(self.size,samples=samples)],ctx.depth_renderbuffer(self.size,samples=samples))
  else:self.target=self.screen=ctx.framebuffer([self.texture],ctx.depth_renderbuffer(self.size))
 def draw(self,models=(Fly(),),top='FFFFFC',base='F5F6F9',time=0,light=(-.57,.79,1.2),shadow=True,transparent=False,gpu=False):
  p=self.p;ctx=self.ctx
  self.target.use();self.target.clear(0.,0.,0.,0.,depth=1.)
  ctx.disable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
  if not transparent:
   b=self.paper
   b['ratio']=float(self.ratio)
   b['top'].value=xyz(top);b['base'].value=xyz(base)
   for i,k in enumerate(['castA','castB','castC']):
    b[k].value=models[i].cast(self.ratio) if i<len(models) and shadow else (99.,99.,0.)
   self.bg.render(gl.TRIANGLES,vertices=3)
  for i,t in enumerate(self.skins):t.use(5+i)
  p['ratio']=float(self.ratio);p['light'].value=tuple(light);p['time']=float(time)
  ctx.enable(gl.DEPTH_TEST|gl.BLEND)
  ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA,gl.ONE,gl.ONE_MINUS_SRC_ALPHA
  for m in sorted(models,key=lambda m:m.depth):
   m.assign(p,self.ratio)
   for i,v in self.shapes:
    p['shade']=i;v.render()
  ctx.disable(gl.DEPTH_TEST|gl.BLEND)
  if self.samples>1:ctx.copy_framebuffer(self.screen,self.target)
  if gpu:return self.texture
  a=self.screen.read(components=4,alignment=4)
  frame=np.frombuffer(a,'u1').reshape(*self.size[::-1],4)[::-1].copy()
  if not transparent and (frame[0,0,3]<252 or frame[-1,-1,3]<252):
   raise RuntimeError(f'Preview backing lost at {time:.4f}, context status {ctx.error}')
  return frame
def rigtest():
 guard.budget(proj)
 r=Wings(1200,675,samples=4)
 shots=[(Fly(span=.64),),(Fly(span=.66,y=.53,angle=27,roll=21,pitch=2,yaw=-4,drive=.39),),(Fly(x=.36,y=.59,span=.72,roll=14,angle=41,yaw=-15),Fly(.73,.39,.39,angle=18,roll=-27,color=1)),(Fly(x=.25,y=.836,span=1.36,angle=11,roll=-12),),(Fly(x=.50,y=.54,span=.69,angle=58,pitch=33,roll=16,yaw=-12),)]
 for i,models in enumerate(shots):
  im=r.draw(models,time=.27*i)
  save(im,proof/f'wing{i}.png');print('Wrote',im.shape,flush=True)
if __name__=='__main__':rigtest()
