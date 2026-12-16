"""Make the moving folded-ink sculpture directly from the drawing program."""
from device import *
from paper import edge,fan
import pleat


def controls():
    tex=[]
    for s in (-1,1):
        coarse,fine=fan(6),fan(12)
        for j,triplet in enumerate(fine):
            def strip(data):
                return np.stack([np.hstack([edge(u,s,0),edge(u,s,1)]) for u in data])
            tex.append(np.concatenate([strip(coarse[j//2]),strip(triplet)],axis=0))
    return np.array(tex,'f4').reshape(24,24,4)


def color(hexcode):
    return tuple(int(hexcode[i:i+2],16)/255. for i in [1,3,5])


def view(x=960.,y=540.,z=1.,yaw=0.,pitch=0.,roll=0.,d=2480.,u=.5,v=.5,depth=0.):
    return dict(aim=(x,y,depth),turn=mat(pitch,yaw,roll),extent=(d,z),balance=(u,v))


def bands(s=0.,dt=0.):
    return tuple(s-dt*j for j in range(12))


def patch_vao(device,p,grid):
    ctx=device.ctx
    pts,idx=[],[]
    offset=0
    for side in range(2):
        for face,(n,m) in enumerate([(5,grid),(1,grid),(1,grid),(5,1),(5,1),(5,grid//4)]):
            x,y=np.meshgrid(np.linspace(0,1,n+1,dtype='f4'),np.linspace(0,1,m+1,dtype='f4'))
            a=np.arange((n+1)*(m+1)).reshape(m+1,n+1)[:-1,:-1].ravel()
            ids=(a[:,None]+np.array([0,1,n+2,n+2,n+1,0])+offset).astype('u4')
            xy=np.stack((x,y,x*0.+face,x*0.+side),axis=-1).astype('f4')
            pts.append(xy.reshape(-1,4))
            idx.append(ids)
            offset+=xy.shape[0]*xy.shape[1]
    return ctx.vertex_array(p,[(ctx.buffer(np.concatenate(pts,axis=0)),'4f','tile')],ctx.buffer(np.concatenate(idx,axis=0)))


class Press:
    def __init__(self,lens):
        self.lens=lens
        self.ctx=ctx=lens.ctx
        self.p=p=ctx.program(vertex_shader=source('press.vert'),fragment_shader=source('press.frag'))
        self.surface=patch_vao(lens,p,72)
        self.atlas=lens.texture(controls(),False)
        send(p,atlas=0,**{f'leaf{k}':color(c) for k,c in enumerate(pleat.leaf)},
                      **{f'iris{k}':color(c) for k,c in enumerate(pleat.iris)})
    def draw(self,t,camera=None,**opts):
        self.atlas.use(0)
        stencil=opts.pop('stencil',None)
        if stencil is not None:stencil.use(1)
        rear=opts.pop('rear',None)
        if rear is not None:rear.use(2)
        settings=dict(time=t,split=(1.,1.),spread=(0.,0.),stagger=0.,
                      splitDelay=.0,light=.48,amount=1.,depth=1.,
                      curl=0.,lift=0.,slit=0.,release=0.,wind=0.,stamp=1.,trial=0,study=0,
                      dieTime=(-1.,0.,0.,0.),die=(0.,0.,1.,1.),dieColor=color('#B5CEA8'),letters=1,
                      converge=(0.,1.,0.,1.),at=(960.,540.),turnPages=(-1.,0.,0.,0.),
                      pressSheet=(1944.,1093.5),reversePage=2,tension=0.,
                      ctrl=(0.,0.,0.),seamStyle=0)
        settings.update(view() if camera is None else camera)
        settings.update(opts)
        send(self.p,**settings)
        # During the stem handoff the leading rib stays solid while the
        # remaining surfaces emerge from it on successive offsets.
        blend=stencil is not None or settings['converge'][3]<.999 or settings['dieTime'][1]>1.
        self.ctx.enable_only(gl.DEPTH_TEST|(gl.BLEND if blend else gl.NOTHING))
        if blend:self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.ctx.depth_func='<='
        self.surface.render(instances=24)
        self.ctx.enable_only(gl.NOTHING)


def demo(width=960,scale=1.):
    lens=Device(width,scale)
    ink=Press(lens)
    for k,(cam,opts) in enumerate([
        (view(),dict(split=(0.,0.))),
        (view(),dict(split=(1.,0.))),
        (view(),dict(split=(1.,1.),spread=(1.,1.))),
        (view(977,475,2.4,-23,-29,26,1650),dict(split=(1.,.4),spread=(.33,.33),light=.55,slit=16.)),
        (view(1135,407,4.35,28,-34,-21,1500),dict(split=(1.,1.),spread=(.6,.6),light=.68)),
        (view(947,425,.92,12,-22,5,2200),dict(split=(1.,1.),spread=(1.,1.),curl=1.,light=.32)),
    ]):
        budget(ROOT)
        def expose(tc,t):
            lens.plate.clear(.000492,.00120,.00226,1.)
            ink.draw(tc,cam,**opts)
        Image.fromarray(lens.output(expose,k*.1)).save(OUT/('type-a-%d.png'%k))

if __name__=='__main__':demo()
