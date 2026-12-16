"""Close-focus composite for the sound port.

Apple's material includes a woven texture. At the point in the move where
individual threads fill the frame this switches to actual interlaced tubes.
Pitch, port contour, orientation and crown all come from the supplied model
and projected texel grid. A single opening at the origin leads into the city.
"""
from core import *

CENTER=vec(.837365,3.0477457,1.6064155)
ORIENT=R(-6.7,31.28,5.035)
FLAT=ORIENT@T(*-CENTER)
PITCH=.02089
PIECES=28

def contour():
    with np.load(ASSETS/'airpods.npz') as data:a=data['part1']
    b=a[(a[:,8]==3)&(np.sum((a[:,:3]-CENTER)**2,axis=1)<.27**2)]
    p=(b[:,:3]-CENTER)@ORIENT[:3,:3].T
    # Support of the convex port at uniform angles. Converting support to
    # radius preserves its slightly flattened polar shape at both ends.
    th=np.linspace(-np.pi,np.pi,192,endpoint=False,dtype='f4')
    n=np.stack((np.cos(th),np.sin(th)),axis=0)
    support=np.max(p[:,:2]@n,axis=0)
    radius=np.min(support[None,:]/np.maximum(.001,n.T@n),axis=1)
    x,y=p[:,0],p[:,1]
    Q=np.column_stack((x*x,x*y,y*y,x,y,np.ones_like(x)))
    crown=np.linalg.lstsq(Q,p[:,2],rcond=None)[0]
    return np.ascontiguousarray(radius,dtype='f4'),crown

class Wire:
    def __init__(self,lens,style=1):
        self.ctx=ctx=lens.ctx
        self.lens=lens
        self.style=style
        fragment=shader('weave.frag')
        vertex=shader('weave.vert')
        if style>0:
            fragment=fragment.replace('#version 430','#version 430\n#define STRANDS 1')
            vertex=vertex.replace('#version 430','#version 430\n#define STRANDS 1')
        self.p=p=ctx.program(vertex_shader=vertex,fragment_shader=fragment)
        ring=24 if style else 16
        nodes=PIECES*(16 if style else 13)
        i,j=np.mgrid[0:nodes,0:ring]
        a=(i*ring+j).ravel()
        b=(i*ring+(j+1)%ring).ravel()
        idx=np.ascontiguousarray(np.stack((a,b,a+ring,a+ring,b,b+ring),axis=1),dtype='u4')
        self.mesh=ctx.vertex_array(p,[],index_buffer=ctx.buffer(idx),index_element_size=4)
        boundary,crown=contour()
        self.edge=ctx.texture((len(boundary),1),1,boundary.tobytes(),dtype='f4')
        self.edge.filter=(gl.LINEAR,gl.LINEAR)
        self.edge.repeat_x=True
        bind(self.p,crown=tuple(crown[:3]),slope=tuple(crown[3:]),pitch=PITCH,
             tube=ring,nodes=nodes,grid=PIECES,outline=0,sectors=float(len(boundary)),pixels=float(lens.h))
    def draw(self,t,h,d,view,pose,signal=0.,bass=.46,excitement=.0,power=1.,pulse=0.,fog=1.):
        ctx=self.ctx
        ctx.enable_only(gl.DEPTH_TEST)
        ctx.depth_func='<='
        self.edge.use(0)
        bind(self.p,P=project(h,d,min(.05,d*.08)),MV=view@pose@np.linalg.inv(FLAT),now=t,
             signal=signal,bass=bass,excitement=excitement,energy=power,pulse=pulse,fog=fog)
        self.mesh.render(instances=PIECES*2)
