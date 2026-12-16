"""Machined handset with sampled front glass and a continuous rounded metal rail."""
from alps import ROOT,C,A,norm,bind,Camera,Alps,gl,np,cv,budget
from art import screen,logo,paper,txt,W,B,O,g,rgba,cartography,sk,focus_plane,card_alignment,MAP_CARD
from pathlib import Path
from dataclasses import dataclass,replace
from bridge import aperture,Aperture
from math import *
@dataclass
class Pose:
    focus:tuple=(960.,540.)
    anchor:tuple=(200.,432.,0.)
    zoom:float=1.
    pitch:float=2.
    yaw:float=-20.
    roll:float=5.
    focal:float=2380.
    def turn(self):
        return g.mat(self.pitch,self.yaw,self.roll)
    def project(self,point):
        P=self.turn()@(np.array(point)-self.anchor)*self.zoom
        return np.array(self.focus)+P[:2]*self.focal/(self.focal-P[2])
    def fill_limit(self):
        # Project the four corners of the visible frame back to phone space.
        # This is the exact overscan needed to avoid sampling the opposite edge
        # of a landscape texture while transitioning from a 3D portrait display.
        turn=self.turn()
        delta=np.array([[0.,0.],[0.,1080.],[1920.,0.],[1920.,1080.]])-self.focus
        equations=turn[:2,:2]+(delta/self.focal)[:,:,None]*turn[2,:2]
        offsets=np.linalg.solve(equations,delta[:,:,None]/self.zoom)[:,:,0]
        edges=np.max(np.abs(offsets+self.anchor[:2]-np.array([200.,432.])),axis=0)
        visible=np.minimum(edges,(200.,432.))
        return 1./max(visible/(768.,432.))
def hull():
    # One uninterrupted screen seam, dark ceramic gasket, diamond-cut lip,
    # rounded titanium edge and a narrow polished underside.
    profile=[(0.,0.,0.,1.,0.),(5.4,0.,0.,1.,1.),(6.7,-.14,.19,.98,1.35),
            (7.4,-.54,.56,.81,1.47),(7.7,-.98,.83,.57,1.5),(7.97,-1.62,1.,0.,2.),
            (8.22,-1.62,0.,1.,2.),(8.86,-1.72,.23,.96,2.),
            (9.5,-1.94,.45,.89,2.),(10.24,-2.36,.63,.77,2.),
            (10.91,-3.11,.82,.59,2.),(11.42,-4.,.934,.357,2.),
            (11.79,-5.24,.993,.147,2.),(11.91,-6.82,1.,0.,2.),
            (11.91,-31.6,1.,0.,2.),(11.85,-33.,.992,-.13,2.),
            (11.56,-34.24,.93,-.35,2.),(10.67,-35.77,.67,-.74,2.),
            (9.12,-36.64,.33,-.94,2.),(7.,-37.,0.,-1.,2.)]
    points=[]
    for i,(cx,cy) in enumerate([(353,47),(353,817),(47,817),(47,47)]):
        for a in np.linspace((i-1)*pi/2,i*pi/2,36):
            points.append((cx,cy,cos(a),sin(a)))
    ring=len(points)
    vertices=[]
    for dr,z,w,v,m in profile:
        for x,y,nx,ny in points:
            vertices.append([x+(47.+dr)*nx,y+(47.+dr)*ny,z,nx*w,ny*w,v,m])
    faces=[]
    for l in range(len(profile)-1):
        for j in range(ring):
            a=l*ring+j
            b=l*ring+(j+1)%ring
            faces += [[a,b,b+ring],[a,b+ring,a+ring]]
    center=len(vertices)
    vertices.append([200.,432.,0.,0.,0.,1.,0.])
    faces += [[center,i,(i+1)%ring] for i in range(ring)]
    return np.array(vertices,'f4'),np.array(faces,'u4')
class Handset:
    def __init__(self,alps):
        self.alps=alps
        self.bridge_mode=3
        film=alps.output.color_attachments[0]
        film.repeat_x=film.repeat_y=False
        ctx=self.ctx=alps.ctx
        self.size=alps.size
        src=Path(__file__).with_suffix('.glsl').read_text('utf8')
        def prog(v,f):
            def s(stage):
                return '#version 430\n#define '+stage+'\n'+src
            return ctx.program(vertex_shader=s(v),fragment_shader=s(f))
        self.bg=prog('QUAD','BACK')
        self.p=prog('BODY','FINISH')
        limits,road,self.card_tap=card_alignment()
        bind(self.p,dict(cardRect=MAP_CARD,cardBounds=limits,cardPoint=road))
        self.bq=ctx.vertex_array(self.bg,[])
        v,f=hull()
        self.body=ctx.vertex_array(self.p,[(ctx.buffer(v.tobytes()),'3f 3f 1f','xyz','norm','material')],ctx.buffer(f.tobytes()))
        self.fbo=ctx.framebuffer([ctx.texture(self.size,4)],ctx.depth_renderbuffer(self.size))
        self.ms=ctx.framebuffer([ctx.renderbuffer(self.size,4,samples=4)],ctx.depth_renderbuffer(self.size,samples=4))
        self.bgtex=ctx.texture((alps.w,alps.h),3)
        dust=alps.frame(Camera((-750.,-190.,2870.),(940.,315.,2550.),36.,-5.,width=0.))
        self.bgtex.write(dust.tobytes())
        self.bgtex.repeat_x=self.bgtex.repeat_y=False
        self.bgtex.build_mipmaps()
        self.panels={}
        self.blank=None
        self.hiStats=None
        tile,cc=paper(636,125,1.,0)
        logo(cc,318.,62.5,636.)
        gray=rgba(tile)[:,:,0]
        self.logo=ctx.texture((636,125),1,gray.tobytes())
        self.logo.build_mipmaps()
        self.logo.repeat_x=self.logo.repeat_y=False
    def surface(self,key):
        if key not in self.panels:
            rgba_=screen(key,3 if self.alps.w<=960 else 4)
            h,w,c=rgba_.shape
            tex=self.ctx.texture((w,h),4,rgba_.tobytes())
            tex.build_mipmaps()
            tex.repeat_x=tex.repeat_y=False
            tex.anisotropy=4
            self.panels[key]=tex
        return self.panels[key]
    def render(self,pose,scene='map',t=0.,touch=0.,opening=0.,camera=None,target=None,appZoom=1.,expand=1.,badge=1.,dotMix=1.,pull=0.,mapTouch=0.):
        ctx=self.ctx
        aim=(363.,758.) if scene=='map' else self.card_tap
        if target is not None:aim=target
        app=Aperture()
        if camera is not None:
            alps=self.alps
            if opening<1.:
                app=aperture(pose,alps.pilot(camera),opening,appZoom,self.bridge_mode)
            alps.draw(replace(camera,frame_crop=app.crop),t)
        self.bgtex.use(0)
        self.surface(scene).use(1)
        self.alps.output.color_attachments[0].use(2)
        use_map=expand<1. or 0.<mapTouch<1.
        if use_map and self.blank is None:
            im=cartography().toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)
            self.blank=ctx.texture((im.shape[1],im.shape[0]),4,im.tobytes())
            self.blank.repeat_x=self.blank.repeat_y=False
            self.blank.build_mipmaps()
            self.blank.anisotropy=4
        if use_map:
            self.surface('ride').use(3)
            self.blank.use(4)
        self.logo.use(5)
        if pull>.001 and self.hiStats is None:
            tile=focus_plane()
            self.hiStats=ctx.texture((tile.shape[1],tile.shape[0]),4,tile.tobytes())
            self.hiStats.repeat_x=self.hiStats.repeat_y=False
            self.hiStats.build_mipmaps()
            self.hiStats.anisotropy=4
        if self.hiStats is not None:self.hiStats.use(6)
        self.ms.use()
        self.ms.clear(0.,0.,0.,1.,depth=1.)
        params=dict(numerals=6,pull=pull,previous=3,undressed=4,watermark=5,badge=badge,dotMix=dotMix,expand=expand,exterior=0,screen=1,film=2,zScale=pose.zoom,focus=pose.focus,anchor=pose.anchor,
                    focal=pose.focal,touch=touch,opening=opening,clockTime=t,resolution=self.size,appZoom=appZoom,
                    mode=0. if scene=='map' else 1.,target=aim,slide=app.shift,frameCrop=app.crop,mapTouch=mapTouch)
        bind(self.bg,params)
        bind(self.p,params)
        self.p['turn'].write(pose.turn().T.astype('float32').tobytes())
        ctx.disable(gl.DEPTH_TEST|gl.BLEND)
        self.bq.render(gl.TRIANGLES,vertices=3)
        ctx.enable(gl.DEPTH_TEST)
        self.body.render(gl.TRIANGLES)
        ctx.disable(gl.DEPTH_TEST)
        ctx.copy_framebuffer(self.fbo,self.ms)
        return self.fbo
    def frame(self,*args,**kwargs):
        f=self.render(*args,**kwargs)
        return np.frombuffer(f.read(components=3,alignment=1),'uint8').reshape((self.alps.h,self.alps.w,3))[::-1].copy()
if __name__=='__main__':
    budget(ROOT)
    a=Alps(960)
    d=Handset(a)
    for i,args in enumerate([
        [Pose((960,540),(197.,388.,0.),2.06,5.,-12.,4.),'ride'],
        [Pose((1070,590),(307.,699.,0.),3.75,16.,-27.,-8.),'map'],
        [Pose((1030,550),(363.,758.,0.),5.14,16.,-22.,-7.),'map',.2,.15],
        [Pose((1240,549),(200.,432.,0.),1.03,4.,-10.,5.),'map',.3,0.,1.,Camera((-615.,-155.,2850.),(200.,145.,2460.),46.,-3.,width=13.)],
    ]):
        budget(ROOT)
        cv.imwrite(str(ROOT/'review'/f'phone{i}.png'),cv.cvtColor(d.frame(*args),cv.COLOR_RGB2BGR))
