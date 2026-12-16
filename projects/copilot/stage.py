"""One plane rig for editor crops, letterforms and printed overlays."""
from editor import *
from press import Press,view
class Stage:
    def __init__(self,lens):
        self.lens=lens
        self.ctx=ctx=lens.ctx
        self.page,self.quad=lens.program('quad.frag','quad.vert')
        self.keyprog,self.keymesh=lens.program('key.frag','quad.vert')
        self.memo={}
        # Bound UI memory through the long page. At full resolution the page
        # alone takes 132 MiB including mip levels. Keep room for its tooltip.
        self.texture_budget=170*1024**2
        self.press=Press(lens)
        self.viewport=lens.screen.size
        self.res=2. if self.viewport[0]>=1280 else 1.25
    def make(self,name,size,scale,draw):
        if name in self.memo:
            self.memo[name]=self.memo.pop(name)
            return self.memo[name]
        required=ceil(round(size[0]*scale)*round(size[1]*scale)*16/3)
        while self.memo:
            used=sum(ceil(tex.width*tex.height*16/3) for tex in self.memo.values())
            if required+used<=self.texture_budget:break
            self.release(next(iter(self.memo)))
        if name not in self.memo:
            w,h=size
            surf=sk.Surface(round(w*scale),round(h*scale))
            c=surf.getCanvas()
            c.clear(0);c.scale(scale,scale)
            draw(c)
            raw=surf.makeImageSnapshot().toarray(alphaType=sk.AlphaType.kPremul_AlphaType)
            self.memo[name]=self.lens.texture(np.ascontiguousarray(raw[:,:,[2,1,0,3]]))
        return self.memo[name]
    def ui(self,name,**opts):
        return self.make(name,(1920,1080),self.res,lambda c:compose(c,**opts))
    def legend(self):
        def draw(c):
            text(c,'Tab',56,114,106,settings=LABEL,ls=TAB_SPACE)
            icon(c,313,117,'arrow',z=.86)
        return self.make('key',(416,224),2.,draw)
    def glyph(self,words,dims=(180,143),size=106,settings=EDITOR,ls=0.,scale=8.):
        return self.make((words,dims,size,settings,ls,scale),dims,scale,
              lambda c:text(c,words,dims[0]*.5,dims[1]*.5,size,align=.5,settings=settings,ls=ls))
    def open(self,rgb=(8,12,16)):
        self.lens.plate.clear(*((x/255)**2.2 for x in rgb),1.)
    def draw(self,tex,dims,pt,rot=None,z=1.,ink=None,opacity=1.,camera=None,crop=(0.,0.,1.,1.),anchor=(.5,.5),mask=(-1.,1.,1.),key=None,slit=(0.,0.,0.,0.)):
        if opacity<=.001:return
        tex.use(0)
        settings=camera or view()
        p,mesh=(self.page,self.quad) if key is None else (self.keyprog,self.keymesh)
        tint=tuple(q/255 for q in (ink>>16&255,ink>>8&255,ink&255)) if isinstance(ink,int) else ink
        send(p,**settings,dims=(dims[0]*z,dims[1]*z),center=pt,
               object=np.eye(3) if rot is None else rot,anchor=anchor,icon=0,
               opacity=clip(opacity),crop=crop,ink=tint if tint is not None else (-1.,-1.,-1.),mask=mask,slit=slit,window=self.lens.size)
        if key is not None:send(p,pressure=key[0],hue=key[1])
        self.ctx.enable_only(gl.BLEND)
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        mesh.render()
        self.ctx.enable_only(gl.NOTHING)
    def key(self,x=1527.,y=753.,z=1.,angle=0.,pressure=0.,a=1.,hue=1.,cam=None):
        self.draw(self.legend(),(640,416),(x,y,0.),mat(-9.-5.*pressure,angle*.53,angle),
                  z=z,key=(pressure,hue),opacity=a,camera=cam)
    def full(self,texture,**kwargs):
        self.draw(texture,(1920,1080),(960.,540.,0.),**kwargs)
    def release(self,*keys):
        for k in keys:
            if k in self.memo:self.memo.pop(k).release()
