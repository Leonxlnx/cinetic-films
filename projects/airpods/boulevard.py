"""One street in two registers. The same city blocks and windows become the song.
All lighting is linear. Spectral texture R and G are the recorded left and right channels.
"""
from city import unit_box,boxes
from core import *

def borough():
    data=boxes()
    # Group rooftop units under the plot on which they stand. Retain the exact
    # positions of the original road grid through the reveal and music pass.
    seen={}
    groups=[]
    for x,z,w,d,y,h,seed,kind in data:
        i=np.sign(x)*(np.floor(abs(x)-1.72)+.5)
        j=np.floor(z/1.12)+.5
        if y<.001:seen[i,j]=h
        groups.append((i,j,seen.get((i,j),1.0),float(y<.001)))
    return np.ascontiguousarray(np.column_stack((data,groups)),dtype='f4')

def lattice(k=6):
    # Subdivided upper surfaces and matching wall edges keep the transition
    # from a square city roof to a liquid crest geometrically continuous.
    faces=[]
    for axis,sign in [(0,1),(0,-1),(1,1),(2,1),(2,-1)]:
        n=np.zeros(3);n[axis]=sign
        a=np.roll(n,1)*sign
        b=np.cross(n,a)
        su=1 if abs(a[1])>.1 else k
        sv=1 if abs(b[1])>.1 else k
        for i in range(su):
            for j in range(sv):
                for u,v in [(0,0),(1,0),(1,1),(0,0),(1,1),(0,1)]:
                    p=n*.5+((i+u)/su-.5)*a+((j+v)/sv-.5)*b
                    faces.append(tuple(p)+tuple(n))
    return np.array(faces,'f4')

class Boulevard:
    def __init__(self,lens):
        self.ctx=ctx=lens.ctx
        self.towers=p=ctx.program(vertex_shader=shader('boulevard.vert'),fragment_shader=shader('boulevard.frag'))
        inst=borough()
        self.count=len(inst)
        self.mesh=ctx.vertex_array(p,[(ctx.buffer(unit_box()),'3f 3f','vert','norm'),(ctx.buffer(inst),'4f 4f 4f/i','plot','info','block')])
        ends=np.ascontiguousarray(inst[(inst[:,11]>.5)&(abs(inst[:,9]+6.35)<22.)],dtype='f4')
        self.finishCount=len(ends)
        self.finish=ctx.vertex_array(p,[(ctx.buffer(lattice()),'3f 3f','vert','norm'),(ctx.buffer(ends),'4f 4f 4f/i','plot','info','block')])
        self.road,self.deck=lens.fs(shader('avenue.frag'))
        if (HERE/'bands.npy').exists():field=np.load(HERE/'bands.npy')
        else:
            ft=np.arange(2646,dtype='f4')[:,None]/60.
            u=np.linspace(0,1,48,dtype='f4')[None,:]
            field=np.stack((.54+.34*np.sin(ft*4.11+u*13.4),.49+.44*np.cos(ft*3.1+u*11.41)),axis=-1)
        self.audio=ctx.texture((field.shape[1],field.shape[0]),2,field.astype('f2').tobytes(),dtype='f2')
        self.audio.filter=(gl.LINEAR,gl.LINEAR)
        self.audio.repeat_x=self.audio.repeat_y=False

    def draw(self,t,view,height=5.,distance=12.,power=1.,radius=-5.,speed=1.,defocus=.0,
             color=.0,shrink=.0,front=100.,pulse=0.,body=1.,record=None,floor=True,towers=True,vanish=0.,sink=-2.,
             crest=-10.,water=-2.,bass=.46,wetContrast=1.):
        ctx=self.ctx
        P=project(height,distance)
        clip=P@view
        eye=tuple(np.linalg.inv(view)[:3,3])
        self.audio.use(0)
        params=dict(now=t,night=power,radius=radius,speed=speed,eye=eye,color=color,daylight=0,
                    shape=shrink,front=front,pulse=pulse,song=0,body=body,vanish=vanish,sink=sink,crest=crest,
                    water=water,audioLow=bass,wetContrast=wetContrast,
                    read=((t if record is None else record)*60.+.5)/2646.)
        if floor:
            ctx.enable_only(0)
            bind(self.road,**params,unproject=np.linalg.inv(clip))
            self.deck.render(vertices=3)
        if towers:
            ctx.enable_only(gl.CULL_FACE|gl.DEPTH_TEST)
            ctx.front_face='ccw'
            ctx.depth_func='<='
            bind(self.towers,**params,VP=clip,view=view)
            if crest>-.49:self.finish.render(instances=self.finishCount)
            else:self.mesh.render(instances=self.count)
