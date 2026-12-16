"""Shape once in Skia and composite each timed glyph directly in OpenGL."""
from art import ROOT,C,sk,g,W,O,txt,width,logo,rgba,paper,cv,np
from math import *
from dataclasses import dataclass
import moderngl as gl
import hashlib
@dataclass
class Print:
    image:object
    left:float
    top:float
    width:float
    height:float
def shader(ctx,v,f):
    source=(ROOT/'titles.glsl').read_text('utf8')
    return ctx.program(vertex_shader='#version 430\n#define '+v+'\n'+source,
                        fragment_shader='#version 430\n#define '+f+'\n'+source)
class Type:
    def __init__(self,a):
        self.ctx=ctx=a.ctx
        self.alps=a
        self.program=shader(ctx,'TYPE_V','TYPE_F')
        self.program['ink'].value=0
        self.quad=ctx.vertex_array(self.program,[])
        self.titlePlane=ctx.framebuffer([a.tex['titlePlate']])
        self.letters={}
        self.folder=C/'stamps-v1'
        self.folder.mkdir(exist_ok=True)
    def stamp(self,name,text,size,font,ls,align=.5):
        if name in self.letters:return self.letters[name]
        if text=='@mark':
            left=-size*.5
            top=-size*.5*95./485.
            w=size
            h=size*95./485.
        else:
            q,advance,m=g.shape(text,font,ls)
            b=q.getBounds()
            left=size*(b.left()/m-advance*align)
            top=size*(b.top()/m+.349)
            w=size*b.width()/m
            h=size*b.height()/m
        a=floor(left)-4
        b=floor(top)-4
        w=ceil(left+w)-a+4
        h=ceil(top+h)-b+4
        identity=repr((name,text,size,font,ls,align,w,h))
        path=self.folder/(hashlib.sha256(identity.encode()).hexdigest()[:14]+'.png')
        if path.exists():pixels=cv.imread(str(path),cv.IMREAD_GRAYSCALE)
        else:
            surface,c=paper(w,h,2.,None)
            if text=='@mark':logo(c,-a,-b,size,W)
            else:txt(c,text,-a,-b,size,W,font,ls,align)
            pixels=rgba(surface)[:,:,3].copy()
            cv.imwrite(str(path),pixels,[cv.IMWRITE_PNG_COMPRESSION,2])
        tx=self.ctx.texture((int(2*w),int(2*h)),1,pixels.tobytes())
        tx.repeat_x=tx.repeat_y=False
        tx.build_mipmaps()
        self.letters[name]=Print(tx,a,b,w,h)
        return self.letters[name]
    def begin(self,fbo,plate=False):
        fbo.use()
        ctx=self.ctx
        ctx.disable(gl.DEPTH_TEST|gl.CULL_FACE)
        if plate:
            ctx.disable(gl.BLEND)
            fbo.clear(0.,0.,0.,0.)
        else:
            ctx.enable(gl.BLEND)
            ctx.blend_equation=gl.FUNC_ADD
            ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.program['signY'].value=1. if plate else -1.
    def end(self):
        self.ctx.disable(gl.BLEND)
    def put(self,sprite,x,y,scale,fill=W,alpha=1.,gate=(-2.,1082.),effect=0,edge=0.):
        if alpha<=.001:return
        if sprite is None:
            rect=(0.,0.,1920.,1080.)
        else:
            sprite.image.use(0)
            rect=(x+scale*sprite.left,y+scale*sprite.top,scale*sprite.width,scale*sprite.height)
        p=self.program
        p['rect'].value=rect
        p['gate'].value=gate
        p['effect'].value=effect
        p['edgeX'].value=edge
        p['dye'].value=(*[k/255. for k in g.rgb(fill)],alpha)
        self.quad.render(gl.TRIANGLE_STRIP,vertices=4)
    def terrain(self,b):
        self.begin(self.titlePlane,True)
        if b<8.:
            k=g.arrival(b,4.,5.46,3.8)
            d=g.step(b,4.,8.)
            x=980.-30.*d
            y=433.+392.*(1.-k)-38.*d-380.*g.ramp(b,7.53,8.)
            z=1522./width('STELVIO',1.,'Race',-.023)
            sprite=self.stamp('STELVIO','STELVIO',z,'Race',-.023)
            self.put(sprite,x,y,(1478.+44.*d)/1522.)
            self.alps.typeDepth=1530.
        else:
            d=g.step(b,12.,16.)
            pin=g.arrival(b,12.,13.02,2.9)
            off=g.ramp(b,15.57,16.)
            x=416.+45.*d
            y=372.-43.*d+595.*(1.-pin)-840.*off
            src=self.stamp('48','48',496./width('48',1.,'Race',.002),'Race',.002)
            self.put(src,x,y,1.,O)
            x=1098.-12.*d
            y=768.-53.*d+531.*(1.-g.arrival(b,12.42,13.43,3.3))-709.*off
            src=self.stamp('HAIRPINS','HAIRPINS',1268./width('HAIRPINS',1.,'Drive',-.018),'Drive',-.018)
            self.put(src,x,y,1.)
            self.alps.typeDepth=4.
        self.end()
    def rising(self,text,start,end,b,x,y,w,fill,delay,face='Drive'):
        size=w/width(text,1.,face,-.022)
        edge=x-w*.5
        for i,letter in enumerate(text):
            v=g.arrival(b,start+i*delay,start+i*delay+1.16,3.8)
            out=g.ramp(b,end-.68+i*.028,end+i*.028)
            if v>0. and out<1. and letter!=' ':
                asset=self.stamp('letter-'+letter,letter,384.,face,-.022,0.)
                self.put(asset,edge-(1.-v-out)*size*.12,y+(.94*(1.-v)-.91*out)*size,
                    size/384.,fill,1.,(y-size*.4,y+size*.43))
            edge+=width(letter,size,face,0.)-.022*size
    def flyover(self,fbo,b):
        self.begin(fbo)
        # Wait until the left glass seam clears the final R. The leading
        # letters land on the low contact at beat 39.62.
        self.rising('FLYOVER',38.98,46.36,b,595.,502.,870.,W,.071)
        v=g.ramp(b,39.92,41.12)*(1.-g.ramp(b,45.34,46.7))
        if v>.001:
            line=self.stamp('subscribers','For Strava subscribers',47.,'Semibold',-.028)
            self.put(line,579.,673.,1.,W,v)
        self.end()
    def finish(self,fbo,b,enter=82.1):
        self.begin(fbo)
        self.put(None,0.,0.,1.,0x080e13,g.ramp(b,enter-.1,enter+1.2),effect=1)
        self.rising('RIDE IT',enter,89.41,b,557.,383.,790.,W,.072)
        self.rising('AGAIN.',enter+.51,89.7,b,520.,678.,836.,O,.069)
        if b>88.93:
            u=g.step(b,88.93,90.)
            self.put(None,0.,0.,1.,O,1.,effect=2,edge=2450.-2920.*u**2)
        self.end()
    def endcard(self,fbo,b):
        self.begin(fbo)
        fbo.clear(*[k/255. for k in g.rgb(O)],1.)
        p=g.arrival(b,90.,91.86,3.8)
        scale=1.+.014*g.step(b,91.74,98.)
        mark=self.stamp('strava','@mark',910.,None,0.)
        self.put(mark,960.,540.,g.mix(621.,872.,p)*scale/910.)
        self.end()
class Exposure:
    """Integrate shutter subframes on the GPU and transfer a single RGB picture."""
    def __init__(self,alps):
        self.ctx=ctx=alps.ctx
        self.w,self.h=alps.size
        self.fbo=ctx.framebuffer([ctx.texture(alps.size,4,dtype='f2')])
        self.program=shader(ctx,'EXP_V','EXP_F')
        self.program['sampleImage'].value=0
        self.quad=ctx.vertex_array(self.program,[])
    def integrate(self,draw,times):
        ctx=self.ctx
        self.fbo.use()
        self.fbo.clear(.0,.0,.0,.0)
        self.program['amount'].value=1./len(times)
        for t in times:
            sample=draw(t)
            self.fbo.use()
            ctx.disable(gl.DEPTH_TEST|gl.CULL_FACE)
            ctx.enable(gl.BLEND)
            ctx.blend_equation=gl.FUNC_ADD
            ctx.blend_func=gl.ONE,gl.ONE
            sample.color_attachments[0].use(0)
            self.quad.render(gl.TRIANGLES,vertices=3)
            ctx.disable(gl.BLEND)
        pixels=self.fbo.read(components=3,alignment=1,dtype='f1')
        return np.frombuffer(pixels,'uint8').reshape((self.h,self.w,3))
