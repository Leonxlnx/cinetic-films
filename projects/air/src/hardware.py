from common import *
import moderngl as gl
import deck
@dataclass
class Pose:
 lid:float=104.
 az:float=-27.
 el:float=18.
 width:float=535.
 target:tuple=(0.,73.,-35.)
 focal:float=2.27
 roll:float=0.
 focus:float=0.
 aperture:float=0.
 light:float=0.
 power:float=1.
 height:float=0.
 key:str=''
 press:float=0.
 other:str=''
 depth:float=0.
 whitebalance:tuple=(1.,1.,1.)
 exposure:float=1.
 grain:float=.0025
 offset:tuple=(0.,0.)
 fit:float=0.
 rim:float=-10.
 def geometry(self):
  az,el,bank=[radians(x) for x in (self.az,self.el,self.roll)]
  normal=V(sin(az)*cos(el),sin(el),cos(az)*cos(el))
  right=V(cos(az),0.,-sin(az)); up=np.cross(normal,right)
  right,up=right*cos(bank)+up*sin(bank),up*cos(bank)-right*sin(bank)
  distance=self.focal*self.width
  eye=np.asarray(self.target)+normal*distance
  a,b=max(3.,distance*.115),3100.+distance
  x,y=self.offset
  projection=V((2*self.focal,0,-x,0),(0,2*self.focal*16/9,-y,0),(0,0,(b+a)/(a-b),2*a*b/(a-b)),(0,0,-1.,0))
  basis=np.stack([right,up,normal])
  mv=np.eye(4,dtype=np.float32);mv[:3,:3]=basis;mv[:3,3]=-basis@eye
  vp=projection@mv
  rays=np.stack([right/(2*self.focal),up*9./(32.*self.focal),-normal-right*x/(2*self.focal)-up*y*9./(32.*self.focal)])
  return vp,eye,rays,(a,b,distance+self.focus,self.aperture)
 def project(self,*pts):
  vp=self.geometry()[0]
  q=np.concatenate([np.array(pts),np.ones((len(pts),1))],axis=1)@vp.T
  return q[:,:2]/q[:,3:4]*V(960,-540)+V(960,540)
def lcd(lid,x=.5,y=.5):
 angle=radians(lid)
 r=110.71+(0.5-y)*188.552
 return ((x-.5)*290.08,.44+r*sin(angle)-.036*cos(angle),-104.5+r*cos(angle)+.036*sin(angle))
class Product:
 def __init__(self,width=1920,samples=4,ctx=None):
  self.ctx=ctx or gl.create_standalone_context(require=330)
  self.ctx.gc_mode='auto'
  ctx=self.ctx;self.w=width;self.h=round(width*9/16)
  self.size=(self.w,self.h)
  def program(vert,frag):
   return ctx.program(vertex_shader=(src/(vert+'.vert')).read_text(),fragment_shader=(src/(frag+'.frag')).read_text())
  self.solid=program('device','device')
  self.background=program('field','stage')
  self.post=program('field','optics')
  self.stage=ctx.vertex_array(self.background,[])
  self.lens=ctx.vertex_array(self.post,[])
  mesh,topo=deck.build()
  self.body=ctx.vertex_array(self.solid,[(ctx.buffer(mesh),'3f 3f 3f','position','norm','materialJointKey')],ctx.buffer(topo))
  self.solid['keyboard']=0;self.solid['mark']=1;self.solid['displayBuffer']=2
  self.post['plate']=3;self.post['distances']=4
  # Resolve the closest legends at the projected key width before sampling them at an angle.
  self.keyboard=self.tex(deck.legends(6144 if width>1280 else 3072));self.apple=self.tex(deck.logo());self.display=None
  self.keyboard.anisotropy=min(8.,ctx.max_anisotropy)
  self.depth=ctx.depth_texture(self.size)
  self.depth.compare_func=''
  self.depth.filter=(gl.NEAREST,gl.NEAREST)
  self.frame=ctx.texture(self.size,4)
  self.frame.repeat_x=self.frame.repeat_y=False
  self.color=ctx.framebuffer([self.frame],self.depth)
  self.samples=samples
  if samples>1:
   self.target=ctx.framebuffer([ctx.renderbuffer(self.size,samples=samples)],ctx.depth_renderbuffer(self.size,samples=samples))
  else:self.target=self.color
  self.complete=ctx.framebuffer([ctx.texture(self.size,4)])
 def tex(self,a,mips=True):
  h,w=a.shape[:2];c=a.shape[2] if a.ndim==3 else 1
  t=self.ctx.texture((w,h),c,np.ascontiguousarray(a).tobytes())
  t.repeat_x=t.repeat_y=False
  if mips:t.build_mipmaps()
  return t
 def set_display(self,im):
  if im is None and self.display:return
  if im is None:im=np.zeros((4,4,4),np.uint8)
  if self.display and (self.display.size!=im.shape[1::-1] or self.display.components!=im.shape[-1]):
   self.display.release();self.display=None
  if self.display is None:self.display=self.tex(im)
  else:self.display.write(memoryview(np.ascontiguousarray(im)));self.display.build_mipmaps()
 def draw(self,p,im=None,read=True):
  gpu=isinstance(im,gl.Texture)
  if not gpu:self.set_display(im)
  self.keyboard.use(0);self.apple.use(1)
  (im if gpu else self.display).use(2)
  self.solid['flipDisplay']=int(gpu)
  self.solid['fit']=float(p.fit)
  self.solid['rim']=float(p.rim)
  vp,eye,rays,focus=p.geometry()
  h=(sin(radians(p.lid)),cos(radians(p.lid)))
  frame=self.target
  frame.use();frame.clear(1.,1.,1.,1.,depth=1.)
  self.ctx.disable(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
  for pr in (self.solid,self.background):
   pr['eye'].value=tuple(eye);pr['hinge'].value=h
   pr['whitebalance'].value=p.whitebalance
  self.background['rays'].write(rays.astype('f4').tobytes());self.background['height']=float(p.height)
  self.stage.render(gl.TRIANGLES,vertices=3)
  self.ctx.enable(gl.DEPTH_TEST)
  pr=self.solid
  pr['vp'].write(vp.T.astype('f4').tobytes())
  pr['stroke'].value=(deck.codes.get(p.key,-1),p.press,deck.codes.get(p.other,-1),p.depth)
  pr['keyLight']=float(p.light); pr['power']=float(p.power)
  self.body.render()
  self.ctx.disable(gl.DEPTH_TEST)
  if self.samples>1:self.ctx.copy_framebuffer(self.color,self.target)
  self.frame.use(3);self.depth.use(4)
  self.complete.use()
  self.post['focus'].value=(*focus[:3],focus[3]*self.w/1920)
  self.post['texel'].value=(1./self.w,1./self.h)
  self.post['exposure']=float(p.exposure);self.post['grain']=float(p.grain)
  self.lens.render(gl.TRIANGLES,vertices=3)
  if read:
   buffer=self.complete.read(components=4,alignment=4)
   return np.frombuffer(buffer,'u1').reshape(self.h,self.w,4)[::-1].copy()
def test():
 guard.budget(proj)
 rt=Product(960,4)
 print('Device',rt.ctx.info['GL_RENDERER'],guard.report(proj),flush=True)
 s,c=surf(2240,1456,hexcol('DCF2FA'))
 c.drawCircle(1120,728,460,paint('5176E0'))
 c.drawCircle(1120,728,236,paint('CCEAFE'))
 label(c,'Display test',1120,1300,52,'143055')
 image=pixels(s)
 poses=[Pose(width=627,target=(0.,82.,-29.)),Pose(lid=.4,az=162,el=50,width=530,target=(0,0,0),roll=-8),Pose(az=-31,el=43,width=99,target=(-41,0,-79),roll=0,aperture=41),Pose(lid=11,az=-72,el=1,width=132,target=(-148,0,-65),roll=-14,aperture=13),Pose(lid=105,az=0,el=13,width=535,target=(0.,86.,-63.)),Pose(lid=105,az=161,el=19,width=500,target=(0.,76.,-82.)),Pose(lid=88,az=-56,el=44,width=373,target=(-8,2,-11)),Pose(lid=50,az=73,el=4,width=423,target=(0.,60.,-10)) ]
 for i,p in enumerate(poses):
  im=rt.draw(p,image if not i else None);save(im,proof/f'device{i}.png')
 print('Done',guard.report(proj))
if __name__=='__main__':test()
