"""Second, substantially different treatment of the musical payoff.

A contiguous closed 3D surface lifts out of the reflecting plane. A six-band
stereo driver moves the surface and the studio lamps. The open line becomes
a continuous ring in the shot of the charging case.
"""
from core import *

class Glass:
    def __init__(self,lens,cols=604,rows=76):
        self.lens=lens
        self.ctx=ctx=lens.ctx
        self.cols=cols;self.rows=rows
        self.p=p=ctx.program(vertex_shader=shader('scoreglass.vert'),fragment_shader=shader('scoreglass.frag'))
        self.mesh=ctx.vertex_array(p,[])
        bands=np.load(HERE/'bands.npy')
        # Three regions of the stereo recording, centered at 80, 650 and 4600 Hz.
        levels=np.stack([np.mean(bands[:,a:b,:],axis=1) for a,b in [(0,13),(13,33),(33,48)]],axis=1)
        w=np.exp(-.5*(np.arange(-6,7)/2.33)**2);w/=sum(w)
        for i in range(3):
            for j in [0,1]:
                a=levels[:,i,j]
                a[:]=np.convolve(a,w,mode='same')
        self.powers=np.ascontiguousarray(levels,np.float32)
        self.style=1
        self.gain=1.
        self.axis=1.
        self.scale=1.
        self.phase=.0
        self.camber=(.0,.0,.0)

    def draw(self,b,h,d,pulse,bass,harm):
        lift=s(b,53.79,56.83)
        end=1.-s(b,72.15,76.66)
        self.anchor=None
        self.brilliance=1.
        if lift*end<.0001:return
        turn=ease(b,69.78,72.08)
        title=ease(b,61.07,65.36)
        time=b*60./117.
        index=time*60.
        lo=min(int(index),len(self.powers)-2)
        levels=mix(self.powers[lo],self.powers[lo+1],index-lo)
        controls={}
        if self.style>1:
            unroll=ease(b,58.31,63.31)
            play=.14+(b-59.59)*.287
            controls=dict(gsMotion=(play,lift,unroll,pulse),gsLeft=tuple(levels[:,0]),gsRight=tuple(levels[:,1]),
                          gsThickness=self.scale,gsRoll=self.axis,gsPhase=self.phase,gsCamber=self.camber)
            self.anchor=dict(**controls,fromGlass=T(0,0,-d),tether=1.-unroll)
            self.brilliance=.055+.21*s(b,54.71,58.61)+.735*unroll
            end*=1.-s(b,60.89,62.87)
            if end<.0001:return
            bind(self.p,**controls)
        arch=T(.02,-.16,-2.83)@R(29.,16.,-11.)
        ctx=self.ctx
        ctx.enable_only(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
        ctx.front_face='ccw'
        ctx.depth_func='<='
        ctx.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        bind(self.p,P=project(h,d),MV=T(0,0,-d),toRing=arch,
            cols=float(self.cols),rows=float(self.rows),clock=(b-56.)*.513,
            index=float(self.style),lift=lift,gain=self.gain,drop=end,axisScale=self.axis,
            size=self.scale,wrap=turn,title=title,drum=pulse,low=bass,tone=harm,
            left=tuple(levels[:,0]),right=tuple(levels[:,1]))
        # Back shell first. Test against the solid product, but keep the
        # transparent shell out of the z buffer. Otherwise, off-axis threads
        # emerging on the far side remain cut off even at zero opacity.
        target=self.lens.ms if self.lens.samples>1 else self.lens.linear
        target.depth_mask=False
        for side in ['front','back']:
            ctx.cull_face=side
            self.mesh.render(gl.TRIANGLE_STRIP,vertices=(self.cols+1)*2,instances=self.rows)
        target.depth_mask=True
        ctx.disable(gl.BLEND)
