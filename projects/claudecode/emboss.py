"""A sampled 3D waveform. Premultiplied rendering of the signed geometry."""
from interface import *

def normal_vector(zoom,pitch,roll,pivot,focus,yaw=.0):
    a,b,d=map(radians,(yaw,pitch,roll))
    u=-sin(a)*cos(b)
    v=-sin(b)
    scale=cos(a)*cos(b)*zoom/focus
    return ((u*cos(d)-v*sin(d))*zoom+pivot[0]*scale,
            (u*sin(d)+v*cos(d))*zoom+pivot[1]*scale,scale)

def raise_on(plane,normal,height):
    base=tuple(p-v*height for p,v in zip(plane.p,normal))
    return Plane(base,plane.a,plane.b)

def geometry(rings=9):
    perimeter=[]
    for end,start in ((0.,pi),(1.,0.)):
        for i in range(rings+1):
            q=start+pi*i/rings
            perimeter.append((end,cos(q),sin(q)))
    shape=[]
    def point(p,kind):
        endpoint,s,t=p
        if kind==0:return (.5,0.,0.,1.,0.,0.,0.,0.,-1.)
        cap,height,top,cosn,sinn={
          1:(1.,0.,1.,0.,-1.),2:(.235,.258,1.,.707,-.707),
          3:(0.,1.,1.,1.,0.),4:(0.,0.,0.,1.,0.)
        }[kind]
        return (endpoint,s,t,top,cap,height,s*cosn,t*cosn,sinn)
    for i,p in enumerate(perimeter):
        q=perimeter[(i+1)%len(perimeter)]
        shape.extend((point(p,0),point(p,1),point(q,1)))
        for k in range(1,4):
            shape.extend((point(p,k),point(p,k+1),point(q,k+1),
                          point(q,k+1),point(q,k),point(p,k)))
    return np.asarray(shape,dtype='f4')

class Press:
    def __init__(self,c,a):
        self.c=c;self.a=a
        g=c.gl
        max_s=int(g.info.get('GL_MAX_SAMPLES',2))
        msaa=4 if max_s>=4 else (2 if max_s>=2 else 0)
        self.rgba=g.renderbuffer(c.shape,4,samples=msaa)
        self.depth=g.depth_renderbuffer(c.shape,samples=msaa)
        self.fbo=g.framebuffer([self.rgba],self.depth)
        self.tex=g.texture(c.shape,4)
        self.tex.repeat_x=self.tex.repeat_y=False
        self.dest=g.framebuffer([self.tex])
        self.over=program(g,'flat','over')
        self.paste=g.vertex_array(self.over,[])
        self.over['uPicture']=0
        geom=geometry()
        self.mesh=g.buffer(geom.tobytes())
        profile=(ROOT/'gl/lift.glsl').read_text(encoding='utf8')
        self.sh=program(g,'track','contact',profile)
        self.shade=g.vertex_array(self.sh,[])
        self.pr=program(g,'relief','relief',profile)
        self.shape=g.vertex_array(self.pr,[(self.mesh,'4f 2f 3f','aPoint','aRoll','aNormal')])
        self.memory=c.w*c.h*(8*max(1,msaa)+4)+self.mesh.size
        print(f'Signed extrusion adds {self.memory/1e6:.2f} MB explicit GL',flush=True)
    def draw(self,p,pl,zoom=1.,pitch=0.,yaw=0.,roll=0.,pivot=(X,Y),focus=1900.,
             press=1.,height=114.,radius=188.,shine=X,polish=1.,shoulder=.08,
             flash=(X,0.,70.,.0),done=UI_RED,ahead='343330',grip=None,shadows=True,
             enamel=0.,pulse=0.,bridge=(0.,0.)):
        c=self.c
        c.flush()
        common={'uWave':0,'uMotion':(p,press,height,radius),'uPrint':(553.6,201.,.72,shoulder),
                'uTouch':press if grip is None else grip,'uPulse':flash}
        self.a.tex.use(0)
        if shadows:
            receiver=pl.shift(X,537.6)
            settings=common|{'uOrigin':receiver.p,'uRight':receiver.a,'uDown':receiver.b,
                             'uBody':(1600.,496.,36.,36.)}
            for name,value in settings.items():self.sh[name]=value
            self.shade.render(gl.TRIANGLE_STRIP,vertices=4)
        self.fbo.use()
        self.fbo.clear(.0,.0,.0,.0,depth=1.)
        g=c.gl
        g.enable_only(gl.DEPTH_TEST)
        g.depth_func='<'
        a,b=map(radians,(yaw,pitch))
        normal=normal_vector(zoom,pitch,roll,pivot,focus,yaw)
        settings=common|{
            'uOrigin':pl.p,'uRight':pl.a,'uDown':pl.b,'uDepth':normal,
            'uSpec':(a,b,shine,polish),'uDone':rgb(done),'uNext':rgb(ahead),
            'uGlaze':(enamel,pulse),'uBridge':bridge}
        for name,value in settings.items():self.pr[name]=value
        self.shape.render(gl.TRIANGLES,instances=self.a.n)
        g.enable_only(gl.BLEND)
        g.copy_framebuffer(self.dest,self.fbo)
        c.fbos[c.current].use()
        self.tex.use(0)
        self.paste.render(gl.TRIANGLE_STRIP,vertices=4)

def signed(c,a,*args,**kwargs):
    if not hasattr(c,'relief'):c.relief=Press(c,a)
    c.relief.draw(*args,**kwargs)

class Impression:
    def __init__(self,c):
        self.c=c
        g=c.gl
        star=svg_mask('asterisk.svg',2048)
        ink=star.crop(star.getbbox())
        self.ink=ink.size
        # Leave transparent guard space for the actual penumbra, even after
        # mip reduction. Trimming to the visible rays clips a moving shadow.
        border=256
        m=Image.new('L',(ink.width+border*2,ink.height+border*2))
        m.paste(ink,(border,border))
        self.mask=g.texture(m.size,1,m.tobytes(),alignment=1)
        self.mask.repeat_x=self.mask.repeat_y=False
        self.mask.build_mipmaps(0,9)
        self.mask.filter=gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR
        self.sh=program(g,'flat','mark')
        self.vao=g.vertex_array(self.sh,[])
        self.memory=m.width*m.height*1.334
        print(f'Vector end mask {m.size} adds {self.memory/1e6:.2f} MB explicit GL',flush=True)
    def print(self,logo=(X,Y,182.,.0),light=(.0,.0,X,.0),color=CORAL,field=PAPER_UI,shutter=None):
        c=self.c
        c.flush()
        c.tex[c.current].use(0)
        self.mask.use(1)
        c.current=c.spare()
        c.fbos[c.current].use()
        settings={'uPicture':0,'uMark':1,'uLogo':logo,'uSurface':light,'uPaper':rgb(field),
                  'uInk':rgb(color),'uOutput':c.shape,'uExtent':self.ink,
                  'uOptical':getattr(c,'mark_optics',(2.9,6.)),
                  'uExposure':shutter or (logo[0],logo[2],logo[0],logo[2])}
        for name,value in settings.items():self.sh[name]=value
        self.vao.render(gl.TRIANGLE_STRIP,vertices=4)

def impression(c,*args,**kwargs):
    if not hasattr(c,'impression'):c.impression=Impression(c)
    c.impression.print(*args,**kwargs)

