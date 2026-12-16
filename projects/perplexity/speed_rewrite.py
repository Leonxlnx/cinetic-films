"""Reduce CPU cost without changing source timing, geometry or camera."""
from machine import *
save=P/'ref'/'transport'
save.mkdir(exist_ok=True)
def source(name):
    q=save/name
    if not q.is_file():q.write_bytes((P/name).read_bytes())
    return q.read_text(encoding="utf-8-sig")
def write(name,text):
    (P/name).write_text(text,encoding='utf-8')
def replace(text,old,new):
    assert old in text,old
    return text.replace(old,new)
t=source('studio.py')
t=replace(t,'''    def copy(self,name='orb',''','''    def partial(self,region,name,**kw):
        # Restrict tiny projected pieces to the part of the framebuffer
        # that can influence them. Every shader still uses world pixels.
        _,_,w,h=region
        self.ctx.scissor=region
        try:
            self.begin(name,**kw)
            data=self.fb.read(viewport=region,components=4,alignment=4)
        finally:
            self.ctx.scissor=None
        self.frames+=1
        if not self.frames%90:guard.budget(P,10)
        return np.frombuffer(data,np.uint8).reshape(h,w,4)
    def copy(self,name='orb',''')
# Set the scissor *after* binding the FBO. glFramebuffer.use resets it.
t=replace(t,"        self.ctx.scissor=region\n        try:\n            self.begin(name,**kw)","        try:\n            self.begin(name,region=region,**kw)")
t=replace(t,"    def begin(self,name='orb',**kw):","    def begin(self,name='orb',region=None,**kw):")
t=replace(t,"        self.fb.use()\n        for i,","        self.fb.use()\n        if region:self.ctx.scissor=region\n        for i,")
write('studio.py',t)
t=source('frame.py')
t=replace(t,'''        self.rgba=self.stage.copy(scene,**self.cfg(kw))
        self.surface=''','''        key=self.parent.locked
        if key is not None and key[0]==scene:
            # A separately exposed 3D insert. The front typography and
            # moving aperture receive their own, shorter sampled shutter.
            if self.parent.plate is None:
                self.parent.plate=self.stage.snap(scene,**self.cfg(key[1]))
            self.rgba=self.parent.plate.copy()
        else:
            self.rgba=self.stage.copy(scene,**self.cfg(kw))
        self.surface=''')
a=t.index("    def lay(self,scene")
b=t.index("    def photo(",a)
t=t[:a]+'''    def influence(self,scene,kw):
        """Conservative projected bounds. Keep original pixel coordinates."""
        r=kw['radius']
        x,y=kw['center']
        if scene=='orb':
            e=abs(kw.get('squeeze',0.))
            rx=r*(1.+e)+7.
            ry=r*(1.+1.8*e)+7.
        elif scene=='study' and kw.get('style')==3:
            roll=kw['squeeze']
            x-=r*cos(kw['pose'])*sin(roll)
            y+=r*cos(kw['pose'])*cos(roll)
            rx=ry=r*1.013+8.
        elif scene=='membrane':
            rx=r+6.
            ry=kw['control'][0]*(1.+1.4*kw['control'][1])+7.
        else:
            return (0,0,self.w,self.h)
        x0=max(0,floor((x-rx)*self.z)-3)
        y0=max(0,floor((y-ry)*self.z)-3)
        x1=min(self.w,ceil((x+rx)*self.z)+3)
        y1=min(self.h,ceil((y+ry)*self.z)+3)
        return x0,y0,max(0,x1-x0),max(0,y1-y0)
    def lay(self,scene='orb',**kw):
        """Composite a rendered layer, cropped to its physical influence."""
        cfg=self.cfg(kw)
        clear=cfg.get('backdrop',1.)<=0.
        region=self.influence(scene,cfg) if clear else (0,0,self.w,self.h)
        x,y,w,h=region
        if not (w and h):return
        if w<self.w or h<self.h:
            pixels=self.stage.partial(region,scene,**cfg)
        else:
            pixels=self.stage.snap(scene,**cfg)
        mode=sk.AlphaType.kUnpremul_AlphaType if clear else sk.AlphaType.kOpaque_AlphaType
        # Keep the contiguous array alive until the synchronous raster draw.
        bitmap=sk.Image.fromarray(pixels,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=mode,copy=False)
        self.c.save()
        self.c.resetMatrix()
        self.c.drawImage(bitmap,x,y)
        self.c.restore()
''' + t[b:]
t=replace(t,"        self.setup={}\n","        self.setup={}\n        self.locked=None\n        self.plate=None\n")
write('frame.py',t)
t=source('paper.py')
t=replace(t,'''def alpha(c,v):
    if v>=1:''','''def alpha(c,v,bounds=None):
    if v>=1:''')
t=replace(t,"    c.saveLayerAlpha(None,round(255*sat(v)))","    if v<=0.:\n        c.save()\n        c.clipRect(xywh(0,0,0,0))\n    else:\n        box=xywh(*bounds) if bounds is not None else None\n        c.saveLayerAlpha(box,round(255*sat(v)))")
write('paper.py',t)
t=source('return_to_subject.py')
a=t.index('    if f>=FIELD_END:')
b=t.index('def inspect():',a)
t=t[:a]+'''    c=s.take('orb',**state)
    if f>=FIELD_END:
        if f<WATCH_END:reminder(c,note,SNOW)
        return
    mask=aperture(f)
    # The lens is already lit in the native render target. Inverting the
    # clip keeps the original insert untouched under the moving paper.
    c.save()
    c.clipPath(mask,sk.ClipOp.kDifference,True)
    rect(c,-2.,-2.,1924.,1084.,PAPER)
    phrase(c,f)
    if f<2077.:
        retract=smooth(f,2051.,2077.)
        with alpha(c,1.-retract,(216.,244.,1488.,126.)):
            if retract>0.:
                with crop(c,216.,244.,1488.,126.):
                    comp.render_panel(c,CARD,lambda:None)
            else:
                comp.render_panel(c,CARD,lambda:None)
    reminder(c,note,INK)
    c.restore()
    if f>=2066.:
        with stencil(c,mask):
            reminder(c,note,SNOW)
    if f<2063.:
        rect(c,CARD.x,CARD.y,CARD.w,CARD.h,HAIR,CARD.r,smooth(f,2063.,2052.),.8*comp.CARD_Z)

''' + t[b:]
write('return_to_subject.py',t)
t=source('computer.py')
a=t.index('    c=s.start(PAPER)\n    expand=')
b=t.index('def draw(s):',a)
t=t[:a]+'''    expand=curve(f,1103.,1152.,(.47,.0,.21,1.))
    g=panel(expand)
    cfg=sphere_pose(f)
    c=s.take('study',**cfg)
    if 1063.<=f<1168.:s.lay('study',**split(f,cfg))
    visible=smooth(f,1094.,1076.)
    slider(c,960.,875.,DEFAULT_DEPTH,visible,0.,1.,f)
    if g.v>=1.:return
    shape=sk.Path()
    h=g.h-g.head
    shape.addRRect(rr(g.x,g.top,g.w,h,g.r))
    shape.addRect(xywh(g.x,g.top,g.w,h-g.r))
    c.save()
    c.clipPath(shape,sk.ClipOp.kDifference,True)
    rect(c,-2.,-2.,1924.,1084.,PAPER)
    render_panel(c,g,lambda:None)
    c.restore()
    # The lower inside half of the 1 px rule sits above the illustration.
    with stencil(c,shape):
        rect(c,g.x,g.y,g.w,g.h,HAIR,g.r,1.-g.v,.8*CARD_Z)
''' + t[b:]
t=replace(t,"zoom=1.,f=0.):","zoom=1.,f=0.,reading=None):")
t=replace(t,"'%d nm'%int(round(d))","'%d nm'%int(round(d if reading is None else reading))")
t=replace(t,"            with alpha(c,smooth(f,812.,828.)):","            with alpha(c,smooth(f,812.,828.),(0.,39.,WID,54.)):")
write('computer.py',t)
t=source('study.py')
t=replace(t,'press,.976,f)','press,.976,f,reading=thickness(round(f)))')
write('study.py',t)
t=source('answer.py')
t=replace(t,"with alpha(c,alive):","with alpha(c,alive,(x,y,w,h)):")
t=replace(t,"with alpha(c,smooth(f,264,277)*smooth(retire,1.,.04)):","with alpha(c,smooth(f,264,277)*smooth(retire,1.,.04),(140.,0.,1640.,321.)):")
t=replace(t,"        with alpha(c,a):","        with alpha(c,a,(-4.,-16.,271.,32.)):")
t=replace(t,"            with alpha(c,1.-q):","            with alpha(c,1.-q,(530.,211.,1230.,261.)):")
write('answer.py',t)
t=source('orb.glsl')
t=replace(t,'ratio>.88&&ratio<1.01','ratio>.956&&ratio<1.015')
write('orb.glsl',t)
