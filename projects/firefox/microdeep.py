from camera import *
import time,cv2,io
cv2.setNumThreads(1)
def ms(name,fn,n=3):
    start=time.perf_counter();cpu=time.process_time()
    for _ in range(n):fn()
    print(name,round((time.perf_counter()-start)*1000/n,3),round((time.process_time()-cpu)*1000/n,3),flush=True)
guard.budget(ROOT,10)
w=896;h=504
s,c=canvas(w,h)
r=R(0,0,w,h)
color=argb('#752D4D')
a=A(AntiAlias=True);b=A(AntiAlias=False)
raw=file(DIR/'1530.jpg').makeRasterImage()
im=raw.withDefaultMipmaps()
desk=picture('desk.jpg')
ar=raw.toarray(colorType=sk.kBGRA_8888_ColorType)
pim=sk.Image.fromarray(ar,sk.kBGRA_8888_ColorType,sk.kOpaque_AlphaType,copy=False)
print('cv2',cv2.__version__,cv2.useOptimized(),ar.shape,'Skia',sk.__version__)
for name,fn in [
    ('raw',lambda:c.drawImageRect(raw,r,LINEAR)),
    ('raw-aa',lambda:c.drawImageRect(raw,r,LINEAR,a)),
    ('raw-no-aa',lambda:c.drawImageRect(raw,r,LINEAR,b)),
    ('desk-linear',lambda:c.drawImageRect(desk,r,LINEAR)),
    ('desk-mip',lambda:c.drawImageRect(desk,r,MIP)),
    ('raw-mip',lambda:c.drawImageRect(im,r,MIP)),
    ('im-linear',lambda:c.drawImageRect(im,r,LINEAR)),
    ('im-aa',lambda:c.drawImageRect(im,r,LINEAR,a)),
    ('src',lambda:c.drawImageRect(im,R(0,0,1800,1020),r,LINEAR,None,sk.Canvas.kFast_SrcRectConstraint)),
    ('src-aa',lambda:c.drawImageRect(im,R(0,0,1800,1020),r,LINEAR,a,sk.Canvas.kFast_SrcRectConstraint)),
    ('src-full',lambda:c.drawImageRect(im,R(0,0,1800,1020),r,LINEAR)),
    ('src-nomip',lambda:c.drawImageRect(raw,R(0,0,1800,1020),r,LINEAR)),
    ('pim-src-nomip',lambda:c.drawImageRect(pim,R(0,0,1800,1020),r,LINEAR)),
    ('lin-gradient',lambda:c.drawRect(r,A(Shader=grad((0,0),(w,h),[UI,WHITE])))),
    ('opaque',lambda:c.drawRect(r,A(Color=color))),
    ('opaque-AA',lambda:c.drawRect(r,A(AntiAlias=True,Color=color))),
    ('transp',lambda:c.drawRect(r,A(Color=argb('#80112255')))),
]:ms(name,fn,2)
for k in ('round','roll','persp','roundp'):
    with local(c):
        if k.startswith('round'):clip(c,1,1,w-2,h-2,7)
        if k=='roll':c.rotate(.21)
        if k.endswith('p'):pose(c,(w/2,h/2),(w/2,h/2),1,-.8,1,2)
        for name,fn in [
            ('raw',lambda:c.drawImageRect(raw,r,LINEAR)),
            ('raw-aa',lambda:c.drawImageRect(raw,r,LINEAR,a)),
            ('src-aa',lambda:c.drawImageRect(im,R(0,0,1800,1020),r,LINEAR,a,sk.Canvas.kFast_SrcRectConstraint)),
            ('copy',lambda:c.drawImage(im,0,0)),
            ('opaque',lambda:c.drawRect(r,A(Color=color))),
            ('transp',lambda:c.drawRect(r,A(Color=argb('#80112255')))),
        ]:ms(k+' '+name,fn,1)

