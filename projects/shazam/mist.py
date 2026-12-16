from paths import *
import moderngl as gl
from math import *
def distant():
    frame=cv.imread(str(C/'treeline'/'520.jpg'))[:390,:,::-1]
    a=np.clip((119.-frame[:,:,0].astype('f'))/38.,0.,1.)
    a[-38:]=1.
    a=cv.GaussianBlur(a,(5,5),.72)
    return np.dstack((frame,(a*255.).astype('u1')))
def spray():
    # Keep the second distant breaker. A patch of bright rock above it disappears
    # when we subtract the undisturbed shoreline from the frames that follow.
    frames=[]
    for i in range(120,169):
        scene=cv.imread(str(C/'spray'/f'{i}.jpg'))
        frames.append(scene[130:535,805:1530].copy())
    ref=frames[0].astype('f')
    tex=[]
    for i,f in enumerate(frames):
        b,g,r=cv.split(f.astype('f'))
        lum=(g+r)*.5
        diff=b-ref[:,:,0]
        u,v=np.meshgrid(np.linspace(-1.,1.,b.shape[1],dtype='f'),np.linspace(1.,0.,b.shape[0],dtype='f'))
        delta=lum-(ref[:,:,1]+ref[:,:,2])*.5
        a=np.clip((diff+delta-13.)/124.,0.,1.)
        key=np.clip((lum-85.)/116.,0.,1.)
        edge=np.clip((1.-u*u-(v-.22)**2*1.72)*4.6,0.,1.)
        light=np.maximum(0.,1.-v*4.3)
        alpha=np.maximum(a*key,light*key*.25)*edge
        alpha*=np.clip((v-.011)*6.,0.,1.)*np.clip((v-.014)*6.,0.,1.)
        alpha=cv.GaussianBlur(alpha,(3,3),.53)
        layer=np.stack((np.clip(lum,0.,255.),255.*alpha),axis=2).astype('u1')
        tex.append(cv.resize(layer,(580,324),interpolation=cv.INTER_AREA))
    return np.stack(tex)
def signatures():
    s=spray()
    preview=np.hstack([np.vstack([cv.resize(s[j,:,:,1],(192,108)) for j in range(i,i+24,6)]) for i in range(0,24,4)])
    cv.imwrite(str(F/'spray-check.jpg'),preview)
    np.save(C/'mist.npy',s)
    print('Spray',s.shape,flush=True)
class Breakers:
    def __init__(self,studio):
        g=studio.g
        self.g=g
        self.prog=p=g.program(vertex_shader=studio.common.replace('#version 430','#version 430\n#define VERTEX')+source('mist.vert'),
            fragment_shader=studio.common+source('mist.frag'))
        self.bo=g.vertex_array(p,[])
        data=np.load(C/'mist.npy')
        d,h,w,c=data.shape
        self.tex=g.texture_array((w,h,d),c,data,dtype='f1')
        self.tex.repeat_x=False;self.tex.repeat_y=False
        p['plate'].value=4
    def draw(self,shot,info):
        if not shot.spray:return
        from stage import setup
        g=self.g
        self.tex.use(4)
        g.enable(gl.BLEND)
        g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        g.depth_mask=False
        setup(self.prog,**info)
        for loc,wh,frame,strength in shot.spray:
            if frame<=0 or frame>=48 or strength<=0.:continue
            end=soft(frame,0,10)*soft(frame,48,38)
            setup(self.prog,anchor=loc,proportion=wh,frame=frame,opacity=strength*end)
            self.bo.render(vertices=6)
        g.depth_mask=True;g.disable(gl.BLEND)
if __name__=='__main__':signatures()
