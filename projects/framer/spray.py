"""Ballistic water shed by the three filled copper outlines."""
from badlands import *

def emission(field,times,q):
    rng=np.random.default_rng(746969)
    rows=[]
    for j,(count,force) in enumerate([(1730,1.08),(2254,.822),(541,.801)]):
        h,w=field.shape[:2]
        shape=field[:,:,j].astype('f')
        mask=(shape>.0).astype('uint8')
        loops,_=cv.findContours(mask,cv.RETR_LIST,cv.CHAIN_APPROX_NONE)
        line=np.vstack(loops)[:,0,:]
        ids=rng.integers(0,len(line),count)
        x,y=line[ids].T
        nx=shape[y,x-3]-shape[y,x+3]
        nz=shape[y+3,x]-shape[y-3,x]
        angle=np.arctan2(nz,nx)+rng.normal(0.,.397,count)
        push=.008+.006*rng.standard_normal(count)
        xp=((x+.5)/w-.5)*2.+np.cos(angle)*push
        zp=(.5-(y+.5)/h)*1.125+np.sin(angle)*push
        speed=(.068+.792*rng.random(count)**1.85)*force
        vertical=(.256+1.123*rng.random(count)**1.57)*force
        start=times[j]+[-.031,-.017,-.018][j]+.046*rng.random(count)**2
        radius=.00098+.00735*rng.random(count)**3.8
        radius*=.87+.34*force
        radius*=.82+.31*speed
        seed=rng.random(count)
        item=np.column_stack([xp,zp,speed*np.cos(angle),speed*np.sin(angle),vertical,start,radius,seed])
        if q==0:item=item[:round(count*.673)]
        rows.append(item.astype('f'))
    return np.vstack(rows)
class Spray:
    def __init__(self,ctx,field,times,quality,size):
        self.ctx=ctx
        p=self.p=program(ctx,'beads.vert','beads.frag')
        send(p,dict(scene=18,pages=4,resolution=size))
        jets=emission(field,times,quality)
        self.mesh=ctx.vertex_array(p,[(ctx.buffer(jets),'2f 3f 3f/i','origin','speed','timing')])
        self.count=len(jets)
    def draw(self,t,camera,wet,dry,view):
        self.ctx.copy_framebuffer(dry,wet)
        wet.use();view.use(18)
        send(self.p,dict(**camera,clock=t))
        self.ctx.enable_only(gl.DEPTH_TEST|gl.BLEND)
        self.ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        self.mesh.render(mode=gl.TRIANGLE_STRIP,vertices=4,instances=self.count)
        self.ctx.enable_only(gl.DEPTH_TEST)
