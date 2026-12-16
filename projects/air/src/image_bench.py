from common import *
guard.budget(proj)
a=np.array(Image.open(assets/'paper.png'))
s,c=surf(960,540)
print(s.imageInfo().colorType(),s.imageInfo().alphaType())
for i in [3,0,1,2]:
 b=cv.cvtColor(a,cv.COLOR_RGBA2BGRA) if i in (0,1) else a
 ct=sk.ColorType.kBGRA_8888_ColorType if i in (0,1) else sk.ColorType.kRGBA_8888_ColorType
 alpha=[sk.AlphaType.kOpaque_AlphaType,sk.AlphaType.kPremul_AlphaType,sk.AlphaType.kPremul_AlphaType,sk.AlphaType.kUnpremul_AlphaType][i]
 t=time.monotonic()
 im=sk.Image.fromarray(b,colorType=ct,alphaType=alpha).withDefaultMipmaps()
 tm=[time.monotonic()-t]
 for m in [sk.SamplingOptions(),sk.SamplingOptions(sk.FilterMode.kLinear),sk.SamplingOptions(sk.FilterMode.kLinear,sk.MipmapMode.kLinear)]:
  t=time.monotonic()
  c.drawImageRect(im,sk.Rect.MakeXYWH(-10.,-110.,1321.,825.),m,sk.Paint(AntiAlias=True))
  tm.append(time.monotonic()-t)
 print(i,'time',[round(x,4) for x in tm],flush=True)
for j in range(3):
 t=time.monotonic()
 a=pixels(s) if j==0 else np.asarray(s) if j==1 else np.asarray(s.makeImageSnapshot())
 print('read',j,a.shape,round(time.monotonic()-t,4),flush=True)
