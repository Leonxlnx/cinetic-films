from intro import *
import notebook as ui
import launch
import triad
def pane(callback,w,h,ss=4):
    p,c=ui.page(w,h,ss)
    callback(c)
    return ui.result(p)
def click():
    p,c=ui.page(86,110,2,None)
    g.pointer(c,22,20,1,-17)
    return ui.result(p)
def link():
    p,c=ui.page(397,84,5,None)
    c.translate(0,-529.)
    ui.saved(c)
    return ui.result(p)
def logo():
    p=cv.imread(str(ROOT/'refs/first-hero.png'),cv.IMREAD_COLOR)
    return p[331:400,387:914][:,:,::-1]
def header():
    p,c=ui.page(1643,85,2,None)
    launch.quick_tools(c)
    g.disk(c,21.,40.,18.,0x080808)
    m=logo()[:,0:87]
    alpha=np.clip((255.-m.mean(2))/222.,0.,1.)
    a=np.repeat(np.rint(alpha*255).astype('uint8')[:,:,None],4,axis=2)
    icon=sk.Image.fromarray(a,colorType=sk.ColorType.kRGBA_8888_ColorType,alphaType=sk.AlphaType.kPremul_AlphaType)
    g.blit(c,icon,7.36,28.64,27.28,21.64)
    ui.L(c,ui.TITLE,59,40,23,ui.D,453)
    return ui.result(p)
def labels():
    p,c=ui.page(300.,560.,8,0)
    for i,t in enumerate((ui.TITLE,*ui.TOPICS,*ui.DETAIL)):
        ui.L(c,t,150.,40.+i*80.,32,0xffffff,410,.5)
    return ui.result(p)[:,:,0]
class Journey(Test):
    look=1.
    negative=1.
    titleLight=1.
    def pad(self,b,j,v):
        self.draw(self.load('transition',('color.glsl','inquiry.glsl','crease.glsl','blackfold.glsl','title.glsl','transition.frag')),self.play,
          {'left':self.texture('sources',lambda:pane(ui.sources,397,398,5),True),
           'middle':self.texture('chat',lambda:pane(launch.with_ideas,812,962,4),True),
           'right':self.texture('studio',lambda:pane(ui.studio,397,650,5),True),
           'outputLink':self.texture('saved',link,True),'launchHead':self.texture('header',header,True),
           'mouse':self.texture('mouse',click,True),'typeQ':self.texture('question',question,True),
           'graphType':self.texture('labels',labels,True)},
           time=b,jitter=j,weight=v,look=self.look,negative=self.negative,titleLight=self.titleLight)
    design=0.
    panorama=2.
    def graph(self,b,j,v):
        if 'branch' not in self.passes:
            code=source('mapB.frag').replace('// INSERT TRIAD',source('triad.glsl'))
            self.passes['branch']=self.pipeline(source('color.glsl')+'\n'+source('title.glsl')+'\n'+code)
        x,z,a,p,k,r,f=triad.generation(b,self.panorama>.5)
        self.draw(self.passes['branch'],self.play,
          {'graphType':self.texture('labels',labels,True),'mouse':self.texture('mouse',click,True)},
          time=b,jitter=j,weight=v,twist=k,unfold=r,fan=f,lens=(a,p),camera=(x,z),design=self.design,
          titleLight=self.titleLight,panorama=self.panorama,splay=triad.scope(b) if self.panorama>.5 else 0.)
    def sample(self,b,j,v):
        if b<9.5:super().sample(b,j,v)
        elif b<21.99:self.pad(b,j,v)
        else:self.graph(b,j,v)
if __name__=='__main__':
    s=Journey()
    for b in (20.36,20.56,21.04,21.52,21.95,22.01,22.52,23.13,23.55,24.06,24.58,25.32,26.03,26.45,27.18,27.51,27.72,27.86,28.09,28.35,28.61,28.84,29.14,29.41,29.76,30.27,31.25,32.36,32.68,33.04,33.35,33.77):
        f=frame(b)
        photo=s.still([(b,(0.,0.),1.)],f)
        cv.imwrite(str(F/f'mapA{round(b*100)}.jpg'),photo,[1,95])
        print(b,f,flush=True)

