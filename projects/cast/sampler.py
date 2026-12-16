"""Stationary optical checks for the final approach to the history list.
No movie writer. The control image integrates source measurements at 5x.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,math
from PIL import Image,ImageDraw
import skia
import numpy as np
import cv2
cv2.setNumThreads(1)
import leaf
from atlas import Sheet
from ink import *


TRIAL=["reference","face","mip","tuned","cover","match","linear"]
SCALE=5
TW,TH=807,169


def image_plane(q):
    h,w=TH*SCALE,TW*SCALE
    s=skia.Surface(w,h)
    c=s.getCanvas()
    c.clear(argb(BLACK))
    c.scale(SCALE,SCALE)
    q.draw(c)
    data=s.makeImageSnapshot().toarray()
    return cv2.resize(data,(TW,TH),interpolation=cv2.INTER_AREA)


def optical(c,q,method):
    if method=="linear":return q.draw(c)
    size=216
    if method=="match":size=min(size,max(72,round(q.size*1.72/8)*8))
    work=words(q.text,size,0,0,q.run.style)
    pad=round(size*.016)+3
    x=math.ceil(work.w)+pad*2
    y=math.ceil(work.h)+pad*2
    s=skia.Surface(x,y)
    p=s.getCanvas()
    p.clear(0)
    ratio=size/q.size
    sigma=math.sqrt(max(0,(ratio*.306)**2-.25)) if method=="cover" else 0
    work.moved(x*.5,y*.5).draw(p,blur=sigma)
    img=s.makeImageSnapshot()
    opts=skia.SamplingOptions(skia.FilterMode.kLinear)
    if method=="mip":
        img=img.withDefaultMipmaps()
        opts=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
    if method=="tuned" and ratio>1.8:
        # Keep a box-shaped footprint through the last turn.
        new_w=round(x*1.65/ratio)
        new_h=round(y*1.65/ratio)
        data=cv2.resize(img.toarray(colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType),(new_w,new_h),interpolation=cv2.INTER_AREA)
        img=skia.Image.fromarray(data,alphaType=skia.kPremul_AlphaType,colorType=skia.kBGRA_8888_ColorType)
    sha=img.makeShader(skia.TileMode.kDecal,skia.TileMode.kDecal,opts)
    mat=skia.Paint(Shader=sha,AntiAlias=True)
    count=1+int(max(14,min(66,round(q.w/20))))*2
    u,v=x/work.w,y/work.h
    mat0,vectors=leaf.center_ribbon(q.w*u,q.h*v,count,5,(0,0),(0,0),0,0,0,0,0)
    xy=leaf.project(mat0,*q.center,0)
    leaf.draw_grid(c,xy,mat,[0xFFFFFFFF]*(count*5),img.width(),img.height())


def compare():
    tests=[("East Hall",59.0541,UI),("Friday at 6",84.8,Style(480,20,-.021)),("Friday at 6",132,TITLE)]
    w,h=407,103
    strip=Image.new("RGB",(len(tests)*(w+8)+8,len(TRIAL)*(h+21)+8),(47,47,47))
    types=ImageDraw.Draw(strip)
    values={}
    sheet=Sheet(TW,TH)
    for i,(text,size,style) in enumerate(tests):
        guard.budget(ROOT,10)
        values[str(size)]={}
        q=words(text,size,103.243,TH/2+.427,style,683,0)
        ref=image_plane(q)
        valid=ref[:,:,0].astype(np.float32)
        band=(valid>25)&(valid<251)
        for j,method in enumerate(TRIAL):
            if method=="reference":image=ref
            else:
                c=sheet.start()
                c.save()
                c.resetMatrix()
                optical(c,q,method)
                c.restore()
                image=sheet.finish()
            result=image[:,:,0].astype(np.float32)
            err=result-valid
            mae=float(abs(err[band]).mean())
            aa=float(abs(err).sum()/band.sum())
            peak=float(abs(err).max())
            thick=float((result-BLACK%256).sum()/(valid-BLACK%256).sum()-1)
            values[str(size)][method]=dict(antialias_error=round(mae,3),total=round(aa,3),worst=round(peak,3),area_delta=round(thick,6))
            col=8+i*(w+8)
            row=8+j*(h+21)
            cut=image[59:59+50,114:114+201,:3]
            img=Image.fromarray(cut[:,:,::-1]).resize((402,100),Image.Resampling.NEAREST)
            strip.paste(img,(col,row))
            types.text((col+1,row+h),f"{size}     {method}      edge MAE {mae:.1f}    total {aa:.1f}   worst {peak:.0f}",
                       fill=(226,223,223))
    for k,data in values.items():
        print("target",k,[(v,x["total"]) for v,x in data.items()],flush=True)
    (ROOT/"review"/"sampler.json").write_text(json.dumps(values,indent=2),"utf8")
    strip.save(ROOT/"review"/"sampler.png")


if __name__=="__main__":
    compare()
    if "pages" in sys.argv:
        import pagecheck
        pagecheck.measure()
        pagecheck.compare()
