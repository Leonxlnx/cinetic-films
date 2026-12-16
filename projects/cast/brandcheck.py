"""Independent check of the clean signature against the press SVG.

Use an SVG document renderer here. The title animation uses the original
Bezier segments through a different path parser. The press CSS is expanded
in memory only, because Skia's standalone XML renderer omits style sheets.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import re
import cv2
cv2.setNumThreads(1)
import skia,numpy as np
from PIL import Image
from encode import REVIEW,read_json,write_json,current
from qc import permanent_report_path,image_at

SVG=ROOT/"assets"/"raycast-wordmark-dark.svg"
BW,BH=708,260
COLORS={"background":[21,21,21],"mark":[255,99,99],"name":[255,255,255]}


def reference():
    doc=SVG.read_text("utf8")
    keys=re.findall(r"\.(cls-\d+)\{([^}]+)\}",doc)
    if len(keys)!=2:raise ValueError("Check original SVG classes")
    for name,declaration in keys:
        rules=[row.split(":",1) for row in declaration.split(";") if row]
        attrs=" ".join(f'{key}="{value}"' for key,value in rules)
        doc=doc.replace(f'class="{name}"',attrs)
    doc=re.sub(r"<defs>.*?</defs>","",doc,flags=re.S)
    dom=skia.SVGDOM.MakeFromStream(skia.MemoryStream(doc.encode("utf8")))
    if dom is None:raise ValueError("SVG parser")
    dom.setContainerSize(skia.Size(759.76,294.36))
    pixels=np.empty((BH,BW,4),np.uint8)
    panel=skia.Surface(pixels,colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
    c=panel.getCanvas()
    c.clear(0xFF151515)
    c.translate(BW*.5,BH*.5)
    k=606./578.89
    c.scale(k,k)
    c.translate(-(90.44+669.33)*.5,-(72.15+222.15)*.5)
    dom.render(c)
    return pixels[:,:,:3].copy()


def stats(ref,target):
    colors={}
    margin=np.ones((7,7),np.uint8)
    for name,rgb in COLORS.items():
        coverage=np.all(ref==rgb,axis=2).astype(np.uint8)
        inside=cv2.erode(coverage,margin).astype(bool)
        if int(inside.sum())<100:raise ValueError("Missing color "+name)
        sampled=target[inside]
        median=np.median(sampled,axis=0)
        delta=np.abs(sampled.astype(np.float32)-rgb)
        colors[name]=dict(expected=rgb,median=median.tolist(),pixels=len(sampled),
             mean=round(float(delta.mean()),4),p95=round(float(np.percentile(delta,95)),2))
    weight=np.array([.2126,.7152,.0722],np.float64)
    ref_l=ref@weight
    test_l=target@weight
    km=38
    union=(ref_l>km)|(test_l>km)
    shared=(ref_l>km)&(test_l>km)
    delta=abs(test_l-ref_l)
    return dict(colors=colors,overlap=round(float(shared.sum()/union.sum()),5),
          mean_luma_error=round(float(np.mean(delta)),4),p99_luma_error=round(float(np.percentile(delta,99)),3))


def validate(name="master"):
    path,meta=current(name)
    if (meta["width"],meta["height"])!=(1920,1080):raise ValueError("Native only")
    ref=reference()
    full=image_at(path,meta,2590,rgb=True)[0]
    target=full[540-BH//2:540+BH//2,960-BW//2:960+BW//2]
    result=stats(ref,target)
    board=np.vstack((ref,np.full((10,BW,3),59,np.uint8),target))
    Image.fromarray(board).save(REVIEW/"signature-actual.png")
    result.update(frame=2590,sha256=meta["sha256"])
    write_json(permanent_report_path(path)/"signature.json",result)
    print("press SVG versus master",result,flush=True)
    return result


if __name__=="__main__":
    if "--drawing" in sys.argv:
        from last import brand
        from atlas import Sheet
        renderer=Sheet()
        c=renderer.start()
        brand(c)
        actual=np.asarray(renderer.image())[540-BH//2:540+BH//2,960-BW//2:960+BW//2]
        print(stats(reference(),actual))
    else:validate()
