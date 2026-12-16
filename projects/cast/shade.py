"""Broad penumbra measurement. Keep the physical radius, sample the diffuse
field at a density corresponding to its smallest standard deviation.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,statistics,time
from atlas import Sheet
from ink import *


def diffused(c,ridge,amount,radius,shade,taps=5.08):
    if amount<.009 or radius<.2:return
    if radius<1.17*taps:
        return native(c,ridge,amount,radius,shade)
    l,u,r,d=bounds(ridge)
    density=taps/radius
    pad=radius*3.86+1
    x=math.floor(l-pad)
    y=math.floor(u-pad)
    w=math.ceil((r+pad-x)*density)
    h=math.ceil((d+pad-y)*density)
    penumbra=skia.Surface(w,h)
    lamp=penumbra.getCanvas()
    lamp.clear(0)
    lamp.scale(density,density)
    lamp.translate(-x,-y)
    native(lamp,ridge,amount,radius,shade)
    c.save()
    c.translate(x,y)
    c.scale(1/density,1/density)
    c.drawImage(penumbra.makeImageSnapshot(),0,0,skia.SamplingOptions(skia.FilterMode.kLinear))
    c.restore()


def native(c,ridge,amount,radius,shade):
    if amount<.009 or radius<.2:return
    c.save()
    c.translate(0,radius*.48)
    c.drawPath(ridge,ink(shade,.27*amount,radius*1.65,radius*.68))
    c.translate(0,-radius*.34)
    c.drawPath(ridge,ink(shade,.14*amount,radius*.48,max(1.71,radius*.23)))
    c.restore()


def costs():
    import envelope
    import cv2
    cv2.setNumThreads(1)
    import numpy as np
    from PIL import Image,ImageDraw
    from commands import MAIL,ACTIVE
    guard.budget(ROOT,10)
    path=ROOT/"review"
    sheet=Sheet()
    ts=[399.7,405,410.6,414.5]
    methods=(0,7.2,4.8,3.8,2.4)
    colors=(0x141414,0x141414,0x141414,0x141414)
    w,h=310,158
    board=Image.new("RGB",(len(ts)*(w+6)+6,len(methods)*(h+21)+7),(46,46,46))
    pen=ImageDraw.Draw(board)
    stats=[]
    for j,t in enumerate(ts):
        refs=0
        for i,k in enumerate(methods):
            guard.budget(ROOT,10)
            envelope.projected=native if k==0 else lambda *x:diffused(*x,k)
            durs=[]
            for _ in range(3):
                c=sheet.start(colors[j])
                start=time.perf_counter()
                envelope.unfold(c,t,MAIL,ACTIVE)
                sheet.finish()
                durs.append((time.perf_counter()-start)*1000)
            image=sheet.a[:,:,:3]
            if k==0:
                refs=image.copy()
                x,y,width,height,_=envelope.scale_at(t,MAIL,ACTIVE)
                u=spine(t,401.3,418,.51,2.4,2.4)
                corner=(round(x+width/2),round(y+mix(.63913*height,76*envelope.S,u)))
            residual=cv2.absdiff(image,refs)
            levels=residual.max(axis=-1)
            active=levels[levels!=0]
            m=int(0 if not len(active) else np.max(active))
            p99=0 if not len(active) else np.percentile(active,99)
            mean=np.abs(residual).mean()
            ms=statistics.median(durs)
            stats.append(dict(t=t,width=k,ms=round(ms,2),maximum=m,p99=round(float(p99),2),
                              changed=len(active),mean=round(float(mean),6)))
            cx,cy=corner
            crop=(image if k==0 else np.minimum(residual,7)*35)[cy-71:cy-71+h,cx-w//2:cx-w//2+w]
            if crop.shape!=(h,w,3):raise ValueError((t,crop.shape))
            loc=(6+(w+6)*j,6+(h+21)*i)
            board.paste(Image.fromarray(crop[:,:,::-1]),loc)
            pen.text((loc[0]+1,loc[1]+h+2),f"{t}   D{k}   {ms:.1f} ms   {p99:.1f} / {m} codes",fill=(216,216,216))
    board.save(path/"softlight.png")
    (path/"softlight.json").write_text(json.dumps(stats,indent=2)+"\n",encoding="utf-8")
    print("summed ms",[(k,round(sum(s["ms"] for s in stats if s["width"]==k),1)) for k in methods],flush=True)


if __name__=="__main__":
    costs()
