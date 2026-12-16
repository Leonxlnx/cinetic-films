"""Hand-laid two-way boulevard through a deterministic scale city."""
from core import *

def boxes(seed=71):
    rng=np.random.default_rng(seed)
    q=[]
    for i in range(-23,23):
        sign=-1. if i<0 else 1.
        for j in range(-38,24):
            if rng.random()<.047:continue
            u=i+.5
            v=j+.5
            x=u+sign*1.72
            z=v*1.12
            low=abs(x)
            h=(.42+rng.random()**1.72*3.35)
            h*=.66+.48*min(1.,low/7.)
            if rng.random()<.084:h*=1.8
            if abs(z)<6. and low<4.2:h*=.54
            if abs(z)<6. and low<6.7:h=min(h,1.9)
            if low<4.2 and z>0.:h=min(h,1.75)
            w=rng.uniform(.52,.89)
            d=rng.uniform(.58,.94)
            def add(dx,dz,width,depth,base,height,kind):
                q.append((x+dx,z+dz,width,depth,base,height,rng.random(),float(kind)))
            add(0.,0.,w,d,0.,h,0)
            if h>2.66 or rng.random()<.16:
                h2=h*rng.uniform(.05,.21)
                add(0.,0.,w*.81,d*.82,h-.002,h2,0)
                h+=h2
                if rng.random()<.67:
                    add(0.,0.,w*.49,d*.52,h-.004,.071,1);h+=.071
                    add(.015,.044,.024,.024,h-.001,.29,2);h+=.29
                    add(.015,.044,.009,.009,h-.002,.26,3)
            else:
                add(-.08,.04,w*.44,d*.5,h-.002,.03+rng.random()*.075,1)
                if rng.random()<.38:add(.161,.114,.11,.14,h-.003,.055,1)
    return np.array(q,'f4')

def unit_box():
    f=[]
    for axis,sign in [(0,1),(0,-1),(1,1),(2,1),(2,-1)]:
        n=np.zeros(3);n[axis]=sign
        a=np.roll(n,1)*sign
        b=np.cross(n,a)
        for u,v in [(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)]:
            p=n*.5+(u-.5)*a+(v-.5)*b
            f.append(tuple(p)+tuple(n))
    return np.array(f,'f4')

class City:
    def __init__(self,lens):
        self.ctx=ctx=lens.ctx
        self.towers=p=ctx.program(vertex_shader=shader('towers.vert'),fragment_shader=shader('towers.frag'))
        inst=boxes()
        self.count=len(inst)
        self.mesh=ctx.vertex_array(p,[(ctx.buffer(unit_box()),'3f 3f','vert','norm'),(ctx.buffer(inst),'4f 4f/i','plot','info')])
        self.road,self.deck=lens.fs(shader('road.frag'))
    def draw(self,t,view,height=5.,distance=12.,power=1.,radius=-5.,speed=1.,defocus=.0):
        ctx=self.ctx
        P=project(height,distance)
        params=dict(now=t,night=power,radius=radius,speed=speed,defocus=defocus)
        ctx.enable_only(0)
        bind(self.road,**params,unproject=np.linalg.inv(P@view),eye=tuple(np.linalg.inv(view)[:3,3]))
        self.deck.render(vertices=3)
        ctx.enable_only(gl.CULL_FACE|gl.DEPTH_TEST)
        ctx.front_face='ccw'
        ctx.depth_func='<='
        bind(self.towers,**params,VP=P@view,view=view)
        self.mesh.render(instances=self.count)
