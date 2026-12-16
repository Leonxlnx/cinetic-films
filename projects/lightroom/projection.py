"""Spatially filtered output from an oversampled linear-light camera."""
from film import *
from guard import report
class Projection(Device):
    def __init__(self,width=1920,scale=1.0,veil=1.,fine=True):
        if scale not in (1.,1.5,2.):raise ValueError(scale)
        internal=int(round(width*scale))
        if internal%16 or width%16:raise ValueError(width)
        super().__init__(internal)
        if internal!=width:
            self.screen.color_attachments[0].release()
            self.screen.release()
            self.screen=self.ctx.framebuffer([self.ctx.texture((width,width*9//16),3)])
        self.gate=self.screen.size
        self.scale=scale
        optical=log2(internal/960.)*veil
        self.grade=dict(reduction=scale,veil=optical)
        self.mips=max(6,ceil(5.7+optical))
        if fine:
            from detail import Detail
            self.detail=Detail(self)
class Native(Film):
    def __init__(self,scale=1.,edition=1,width=1920,veil=1.,fine=True):
        super().__init__(lens=Projection(width,scale,veil,fine),edition=edition)
    def frame(self,k,samples=6):
        t=k/60.
        n=sample_count(t,samples)
        if 19.448<t<19.977 or 21.002<t<21.821:n=samples
        if 33.381<t<35.76:n=samples
        return self.lens.output(self.expose,t,n,span(t))
