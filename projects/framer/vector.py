"""Expose the editor and final page as actual vector art at each shutter sample.

Both Skia and the compositor draw into the same local OpenGL context. The
multisample target resolves directly into the texture read by the next pass.
No recording of the editor or intermediate compressed plate is involved.
"""
from art import *
import moderngl as gl
class VectorSurface:
    def __init__(self,ctx,resolution,quality):
        self.ctx=ctx
        gr=self.gr=sk.GrDirectContext.MakeGL()
        if gr is None:raise RuntimeError('No Skia GL rasterizer. Choose the CPU engine.')
        gr.setResourceCacheLimit(150*1024*1024)
        w,h=resolution
        samples=min(ctx.info['GL_MAX_SAMPLES'],8 if quality==2 else 4 if quality==1 else 2)
        self.storage=ctx.renderbuffer((w,h),4,samples=samples)
        self.msaa=ctx.framebuffer([self.storage])
        self.plates={}
        fmt=sk.GrGLFramebufferInfo(self.msaa.glo,0x8058)
        self.target=sk.GrBackendRenderTarget(w,h,samples,0,fmt)
        self.surface=sk.Surface.MakeFromBackendRenderTarget(gr,self.target,sk.kTopLeft_GrSurfaceOrigin,sk.kRGBA_8888_ColorType,None)
        if self.surface is None:raise RuntimeError('Skia could not open the vector target.')
        self.canvas=self.surface.getCanvas()
        self.canvas.scale(w/1920,w/1920)
        print('Vector surface',w,h,samples,'samples',flush=True)
    def draw(self,texture,draw,*args):
        ctx=self.ctx
        if texture.glo not in self.plates:self.plates[texture.glo]=ctx.framebuffer([texture])
        self.gr.resetContext()
        self.canvas.save()
        self.canvas.clear(0)
        try:
            draw(self.canvas,*args)
            self.surface.flushAndSubmit()
        finally:
            self.canvas.restoreToCount(1)
        ctx.enable_only(gl.NOTHING)
        ctx.disable_direct(0x0B90) # stencil
        ctx.disable_direct(0x8DB9) # framebuffer sRGB
        ctx.scissor=None
        ctx.multisample=True
        ctx.copy_framebuffer(self.plates[texture.glo],self.msaa)
    def close(self):
        if self.gr is None:return
        self.canvas=None;self.surface=None;self.target=None
        self.msaa.release();self.storage.release()
        for f in self.plates.values():f.release()
        self.plates={}
        self.gr.releaseResourcesAndAbandonContext()
        self.gr=None
