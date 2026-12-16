"""The interface in its own typography, plus a small physical-pixel drawing system."""
from studio import *
from tiles import FACES
from functools import lru_cache
import uharfbuzz as hb

SURFACE=0xffffff;FG=0x1b1b1c;GRAY=0x6f6f72;LINE=0xe6e6e8;AZURE=0x2f87fb;NIGHT=0x13182b
ANY=(-8000.,-8000.,9920.,9080.)
REGION=(0.,0.,1920.,1080.)
IDENT=(.0,.0,1.)
NEUTRAL=(.0,.0,.0,.0)
CLEAN=(0.,0.,1.,1.)
def color(i):
    if not isinstance(i,int):return i
    return ((i>>16&255)/255.,(i>>8&255)/255.,(i&255)/255.)
def blend(a,b,t):return tuple(mix(x,y,t)for x,y in zip(color(a),color(b)))
def fit(ax,ay,s,px=960.,py=540.):return (px-ax*s,py-ay*s,s)
def adjust(face,dx,dy,k=1.):
    x,y,s=face
    return(x+dx*s,y+dy*s,k*s)
def point(view,x,y):
    left,top,k=view
    return(left+k*x,top+k*y)
def box(view,x,y,w,h):
    left,top,k=view
    return(left+k*x,top+k*y,left+k*(x+w),top+k*(y+h))
def union(a,b):
    return min(a[0],b[0]),min(a[1],b[1]),max(a[2],b[2]),max(a[3],b[3])
def limit(s,t):
    return(max(s[0],t[0]),max(s[1],t[1]),min(s[2],t[2]),min(s[3],t[3]))
def text_bounds(fig):
    x,y,w,h=fig
    return (x+w*.5,y+h*.5)

class Letterpress:
    def __init__(self):
        doc=load(CACHE/'type.json')
        self.rect=doc['records']
        h,w=doc['shape']
        for k,r in self.rect.items():
            r['uv']=(r['x']/w,r['y']/h,(r['x']+r['w'])/w,(r['y']+r['h'])/h)
            r['fit']=(r['dx'],r['dy'],r['w']/r['cell'],r['h']/r['cell'])
        self.font={}
        for name,(p,_)in FACES.items():
            face=hb.Face(p.read_bytes())
            f=hb.Font(face)
            f.scale=(face.upem,face.upem)
            self.font[name]=(f,float(face.upem))
    @lru_cache(maxsize=2048)
    def layout(self,name,txt,track):
        if not txt:return (),NEUTRAL,.0
        face,units=self.font[name]
        buf=hb.Buffer()
        buf.add_str(txt)
        buf.guess_segment_properties()
        hb.shape(face,buf,{'liga':False,'clig':False,'calt':False,'kern':True})
        placed=[]
        extents=None
        x=.0
        for g,v in zip(buf.glyph_infos,buf.glyph_positions):
            key=name+':'+str(g.codepoint)
            dx=x+v.x_offset/units
            dy=-v.y_offset/units
            if key in self.rect:
                r=self.rect[key]
                l,t,bottomx,bottomy=r['ink']
                bounds=(dx+l,t+dy,dx+bottomx,bottomy+dy)
                extents=union(extents,bounds)if extents else bounds
                l,t,w,h=r['fit']
                placed.append((dx+l,dy+t,w,h,r['uv'],int(g.cluster)))
            elif not txt[g.cluster].isspace():raise ValueError((name,key,txt[g.cluster],txt))
            x+=v.x_advance/units+track
        return tuple(placed),extents or NEUTRAL,x-track
    def measure(self,txt,em=1.,face='text',track=-.018):
        b=self.layout(face,txt,track)[1]
        return (b[2]-b[0])*em,(b[3]-b[1])*em
    def width(self,txt,em=1.,face='text',track=-.018):return self.layout(face,txt,track)[2]*em

class Paintbox:
    def __init__(self,lens):
        self.lens=lens
        self.press=Letterpress()
        for key,p in (('letters','type.png'),('tile','app.png')):
            img=Image.open(CACHE/p)
            n=len(img.getbands())
            texture=lens.gl.texture(img.size,n,img.tobytes(),alignment=1)
            texture.repeat_x=texture.repeat_y=False
            texture.build_mipmaps(0,7)
            texture.filter=(gl.LINEAR_MIPMAP_LINEAR,gl.LINEAR)
            lens.units[key]=texture
            lens.alloc+=int(img.width*img.height*n*1.33334)
        fields=6
        size=fields*16*4096
        buf=lens.gl.buffer(reserve=size,dynamic=True)
        lens.alloc+=size
        self.buf=buf
        desc=[(buf,'4f 4f 4f 4f 4f 4f /i','area','paint','style','loc','bounds','flair')]
        lens.compile('surface',source('surface.glsl'),source('surface.vert'),desc)
        self.batch=[]
        print('including typography',round(lens.alloc/2**20,2),'MiB',flush=True)
    def group(self,view=IDENT,clip=REGION,alpha=1.):return Group(self,view,clip,alpha)
    def submit(self,dst=None):
        if not self.batch:return
        v=np.asarray(self.batch,dtype='f4')
        n=v.shape[0]
        if n>4096:raise RuntimeError('oversize group')
        self.buf.write(v)
        z=self.lens
        g=z.gl
        g.disable(gl.DEPTH_TEST)
        g.enable(gl.BLEND)
        g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        z.use('surface',dst or z.image,('letters','tile')).render(gl.TRIANGLE_STRIP,vertices=4,instances=n)
        g.disable(gl.BLEND)
        self.batch.clear()

class Group:
    """An axis-aligned UI stage, in the coordinates of the reference system."""
    def __init__(self,box,view,clip,alpha):
        self.paint=box
        self.press=box.press
        self.batch=box.batch
        self.cam=view
        self.l,self.t,self.z=view
        self.a=alpha
        self.clip=clip
    def group(self,x=.0,y=.0,scale=1.,clip=None,a=1.):
        return Group(self.paint,adjust(self.cam,x,y,scale),limit(self.clip,box(self.cam,*clip))if clip else self.clip,self.a*a)
    def at(self,x,y):return self.l+x*self.z,self.t+y*self.z
    def quad(self,x,y,w,h,ink,a,style,uv=CLEAN,fx=NEUTRAL):
        k=self.z
        a*=self.a
        if a<.0005 or w<=.0 or h<=.0:return
        l=self.l+x*k;t=self.t+y*k
        w*=k;h*=k
        off=(w+h if fx[0]else .0)+abs(style[2])*3.+3.
        if l+w+off<self.clip[0]or t+h+off<self.clip[1]or l-off>self.clip[2]or t-off>self.clip[3]:return
        self.batch.append((l,t,w,h,*color(ink),a,*style,*uv,*self.clip,*fx))
    def tile(self,x,y,w,h,r=0.,ink=SURFACE,a=1.,border=0.,blur=0.,fx=NEUTRAL):
        self.quad(x,y,w,h,ink,a,(0.,r*self.z,blur*self.z,border*self.z),fx=fx)
    def disc(self,x,y,r,ink=FG,a=1.,border=.0,blur=.0,fx=NEUTRAL):
        self.tile(x-r,y-r,2*r,2*r,r,ink,a,border,blur,fx)
    def shadow(self,x,y,w,h,r,z=1.,a=1.,ink=NIGHT):
        # Paired penumbras for soft contact and a moving highlight.
        self.tile(x,y+z*13.,w,h,r,ink,.096*a,blur=20.*z)
        self.tile(x,y+z*2.7,w,h,r,ink,.12*a,blur=4.*z)
    def symbol(self,key,x,y,size,ink=FG,a=1.,blur=.0,fx=NEUTRAL,center=True):
        glyph=self.press.rect[key]
        l,t,w,h=glyph['fit']
        if center:x-=size*.5;y-=size*.5
        self.quad(x+l*size,y+t*size,w*size,h*size,ink,a,(1.,0.,blur,.0),glyph['uv'],fx)
    def app(self,x,y,size,a=1.):
        k=size*1.04
        self.quad(x-k*.5,y-k*.5,k,k,SURFACE,a,(2.,0.,0.,0.))
    def sky(self,phase=0.,level=1.,a=1.):
        self.quad(-1.,-1.,1922.,1082.,SURFACE,a,(3.,phase,0.,level))
    def halo(self,x,y,s,ink,a=.8,s2=None,ang=0.):
        s2=s if s2 is None else s2
        self.quad(x-s,y-s2,2.*s,2.*s2,ink,a,(4.,.0,.0,.0),fx=(ang,.0,.0,.0))
    def pointer(self,x,y,s=73.,hand=False,press=.0,a=1.,ang=0.,tone=0):
        k=s*(1.-.139*press)
        what='hand'if hand else 'arrow'
        u=x-k*(.399 if hand else .12)
        v=y-k*(.095 if hand else .103)
        fx=(ang,.0,.0,.0)
        self.symbol(what+'-rim',u+.015*s,v+.074*s*(1.-.79*press),k,NIGHT,.29*a,3.8,fx,False)
        self.symbol(what+'-rim',u,v,k,FG if hand or tone else SURFACE,a,0.,fx,False)
        self.symbol(what,u,v,k,SURFACE if hand or tone else 0x111217,a,0.,fx,False)
    def text(self,txt,x,y,em,face='text',ink=FG,a=1.,track=-.018,ax=.0,ay=.5,blur=.0,fx=NEUTRAL,parts=None):
        # ax/ay anchor the *visible* glyph ink. None addresses the raw baseline and advance.
        glyphs,b,adv=self.press.layout(face,txt,track)
        x0=x-em*mix(b[0],b[2],ax)if ax is not None else x
        y0=y-em*mix(b[1],b[3],ay)if ay is not None else y
        k=self.z*em
        X=self.l+x0*self.z;Y=self.t+y0*self.z
        o=self.a*a
        alpha=color(ink)
        if o>.0002:
            l,t,r,d=self.clip
            common=(1.,.0,blur,.0)
            for dx,dy,w,h,uv,i in glyphs:
                qx=X+dx*k;qy=Y+dy*k;qw=w*k;qh=h*k
                if qx+qw<l or qy+qh<t or qx>r or qy>d:continue
                hue=alpha if parts is None else color(parts[i])
                self.batch.append((qx,qy,qw,qh,*hue,o,*common,*uv,*self.clip,*fx))
        return x0+em*b[0],y0+em*b[1],x0+em*b[2],y0+em*b[3]
    def line(self,txt,h=76.,x=960.,y=540.,face='display',ink=FG,a=1.,track=-.031,fx=NEUTRAL,blur=.0):
        w0,h0=self.press.measure(txt,1.,face,track)
        return self.text(txt,x,y,h/max(.01,h0),face,ink,a,track,.5,.5,blur=blur,fx=fx)
    def signature(self,x=960.,y=540.,h=104.,size=169.,gap=39.,ink=SURFACE,a=1.):
        mark=self.press.rect['word']
        w=h*(mark['fit'][2]+2.*mark['fit'][0])
        total=w+gap+size
        self.app(x-total*.5+.5*size,y,size,a)
        self.symbol('word',x+total*.5-w,y-h*.5,h,ink,a,center=False)

class Editing(Lens):
    def __init__(self,width=768,scale=1.15,detail=1):
        super().__init__(width,scale,detail)
        self.draw=Paintbox(self)
        self.ui=self.draw.group()
        self.flush=self.draw.submit
    def stage(self,t):
        self.clear()
        q=self.ui
        if t<2.:
            q.sky(.122*t,.06 if t<1. else 1.)
            q.signature(ink=0x141627 if t<1. else SURFACE)
        elif t<4.:
            q.sky(-.64,.06)
            q.line('Point to it in Codex.',h=78 if t<3. else 65,face='display'if t<3. else 'text')
        elif t<6.:
            q.sky(.21,.43)
            tile=(312.,368.,1296.,344.,66.)
            q.shadow(*tile,z=3.,a=1.3)
            q.tile(*tile)
            q.symbol('2/3',463.,540.,114.)
            q.text('Make it bloom on hover.',597.,540.,73.,'text',ink=FG,track=-.028)
            q.pointer(508.,557.,135.,hand=t>5.)
        else:
            q.sky(-.1,.95)
            q.tile(180.,182.,1560.,716.,71.)
            q.text('1 comment',630.,307.,47.,'text',ink=0x5c5c61)
            q.text('Make it bloom on hover.',633.,483.,72.,'display',ink=FG,track=-.031)
            q.line('Codex',h=92.,y=666.,face='text')
            q.app(420.,464.,182.)
        self.flush()
if __name__=='__main__':
    lens=Editing(768,1.42)
    sheet(lens,[(str(k),[k+.1])for k in range(6)],'ui1',cols=2,kind='ui')
