"""The crease from the Update press travels through the changed rows.
Screen coordinates are reconstructed from the measured panel geometry.
"""
from editor import *
CREASING=14.415
RESTING=15.697
def seam(t):
    x,y,z=view(t)
    keys=[
        (CREASING,1475.,225.,8.,.0,.0,1.),
        (COMMIT,1475.,224.,18.,2.8,.046,4.),
        (14.566,1467.,214.,72.,9.67,.128,11.38),
        (14.727,1444.,191.,127.,12.32,.108,14.18),
        (14.844,1441.,167.,143.,12.43,.052,14.74),
        (14.96,1440.,143.,143.,9.67,.0,13.43),
        (15.084,1438.,113.,131.,6.82,-.038,10.36),
        (15.201,1419.,94.,104.,3.13,-.011,5.44),
        (15.387,1406.,92.,87.,.74,.0,1.82),
        (15.519,1406.,92.,87.,.55,.0,1.17),
        (GO,1406.,92.,87.,.072,.0,1.04),
        (RESTING,1406.,92.,87.,0.,.0,1.04)]
    a,b,w,h,k,d=trace(keys,t)
    return dict(view=(x,y,z),ridge=(a,b,w,h),fold=(k,d),clock=t)
class Pocket:
    def __init__(self,ctx,q):
        self.ctx=ctx
        nx=88 if q else 68
        ny=252 if q else 138
        coords=np.array(np.meshgrid(np.linspace(1295,1586,nx),np.linspace(62,244,ny)),'f').transpose(1,2,0).copy()
        p=self.p=program(ctx,'crease.vert','crease.frag')
        send(p,dict(editor=12,pulp=9))
        self.sheet=ctx.vertex_array(p,[(ctx.buffer(coords),'2f','coord')],ctx.buffer(tris(ny,nx)))
    def draw(self,t):
        send(self.p,seam(t))
        self.sheet.render()
class Tip:
    def __init__(self,ctx):
        self.ctx=ctx
        s=sk.Surface(768,768)
        c=s.getCanvas();c.clear(0);c.scale(6.,6.);c.translate(34.,30.);c.rotate(-9.)
        cursor_shape(c)
        pix=s.makeImageSnapshot().toarray(colorType=sk.kRGBA_8888_ColorType,alphaType=sk.kPremul_AlphaType)
        self.icon=ctx.texture((768,768),4,pix)
        self.icon.repeat_x=self.icon.repeat_y=False
        self.icon.build_mipmaps()
        p=self.p=program(ctx,'cursor.vert','cursor.frag')
        p['cursor']=20
        self.blit=ctx.vertex_array(p,[])
    def draw(self,t,alpha=1.):
        x,y=point(t,*pointer_pose(t))
        z=view(t)[2]
        press=max(pulse(t,k,.049) for k in (SELECT,OPEN,SWAP,PRESENT,COMMIT,GO))
        visible=ramp(t,3.63,3.88)*(1.-ramp(t,GO+.05,GO+.15))*alpha
        z*=float((.303-.049*press)*(.9+.1*visible))
        self.ctx.enable_only(gl.BLEND)
        self.ctx.blend_func=gl.ONE,gl.ONE_MINUS_SRC_ALPHA
        self.icon.use(20)
        send(self.p,dict(point=(x,y,z),alpha=visible))
        self.blit.render(vertices=3)
