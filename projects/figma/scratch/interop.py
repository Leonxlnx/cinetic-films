import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from common import *
import moderngl as gl
import time
from controls import modal,panel
from poster import cloth,shade
ctx=gl.create_standalone_context(require=430)
ctx.enable_only(gl.NOTHING)
ctxw=448
ctxh=252
surface_tex=ctx.texture((ctxw,ctxh),4)
fb=ctx.framebuffer([surface_tex])
skctx=sk.GrDirectContext.MakeGL()
print(ctx.info['GL_RENDERER'],skctx,flush=True)
info=sk.GrGLFramebufferInfo(fb.glo,0x8058)
target=sk.GrBackendRenderTarget(ctxw,ctxh,1,0,info)
s=sk.Surface.MakeFromBackendRenderTarget(skctx,target,sk.kTopLeft_GrSurfaceOrigin,sk.kRGBA_8888_ColorType,None)
print(s,flush=True)
c=s.getCanvas()
c.scale(ctxw/1920.,ctxw/1920.)
times=[]
for j in range(5):
    guard.budget(ROOT)
    start=time.perf_counter()
    skctx.resetContext()
    c.clear(color(0xEFEFEF))
    cloth(c,0.)
    shade(c,1476,477,352)
    xf(c,576,142,2.77)
    modal(c,28.96,28.96)
    c.restore()
    s.flushAndSubmit()
    ctx.enable_only(gl.NOTHING)
    ctx.disable_direct(0x0B90)
    ctx.scissor=None
    fb.use()
    px=np.frombuffer(fb.read(components=3,alignment=1),np.uint8).reshape((ctxh,ctxw,3))
    times.append((time.perf_counter()-start)*1000)
    print(ctx.error,px[0,0],round(times[-1],1),flush=True)
cv.imwrite(str(S/'interop.jpg'),cv.cvtColor(px,cv.COLOR_RGB2BGR),[cv.IMWRITE_JPEG_QUALITY,96])
del c,s,target
skctx.releaseResourcesAndAbandonContext()
del skctx,fb,surface_tex
