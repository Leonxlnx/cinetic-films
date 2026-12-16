"""Inspect the same fixed native crop in the original drawing and in the
local master. No full-size still sequence is written.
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
import numpy as np
from purity import draw
from exposure import Camera,plan


RULE=ROOT/"details.json"
VIEW=ROOT/"review"
W,H=288,162


def positions():
    triples=json.loads(RULE.read_text("utf-8"))
    for f,x,y in triples:
        l=max(0,min(1920-W,x-W//2))
        u=max(0,min(1080-H,y-H//2))
        yield f,x,y,l,u


def location(j):
    return 7+(j%5)*(W+7),7+(j//5)*(H+22)


def compare(first,second):
    delta=np.abs(first.astype(np.float32)-second)
    d=np.sum(delta*np.array([.2126,.7152,.0722],np.float32),axis=-1)
    y0=first@np.array([.2126,.7152,.0722],np.float64)
    y1=second@np.array([.2126,.7152,.0722],np.float64)
    mse=np.mean((y1-y0)**2)
    return dict(mean_rgb=round(float(delta.mean()),3),mean_y=round(float(np.mean(abs(y1-y0))),3),
           y_psnr=round(10*math.log10(255**2/max(1e-8,mse)),2),rgb_p99=round(float(np.percentile(d,99)),2))


def make(export="drawing"):
    camera=None
    points=list(positions())
    width=5*(W+7)+7
    height=(H+22)*math.ceil(len(points)/5)+7
    out=Image.new("RGB",(width,height),(48,48,49))
    labels=ImageDraw.Draw(out)
    results={}
    source=VIEW/"loupe-drawing.png"
    if export=="drawing":
        camera=Camera(draw=draw)
    else:
        from qc import current,image_at
        path,meta=current(export)
        original=Image.open(source).convert("RGB")
    for j,(f,x,y,l,u) in enumerate(points):
        guard.budget(ROOT,10)
        pos=location(j)
        if camera:
            samples=camera.frame(f)[u:u+H,l:l+W,2::-1].copy()
            notes=f"{plan(f).samples} samples"
        else:
            if not meta["first"]<=f<meta["stop"]:continue
            if (meta["width"],meta["height"])!=(1920,1080):raise ValueError("use a native cut")
            frame=image_at(path,meta,f-meta["first"],rgb=True)[0]
            samples=frame[u:u+H,l:l+W]
            a,b=pos
            before=np.asarray(original.crop((a,b,a+W,b+H)))
            stats=compare(before,samples)
            results[f]=stats
            notes=f"{stats['y_psnr']:.1f} dB"
        out.paste(Image.fromarray(samples),pos)
        labels.text((pos[0]+2,pos[1]+H+2),f"{f}   {x} {y}     {notes}",fill=(225,223,221))
    out.save(VIEW/("loupe-"+export+".png"))
    if results:
        details={"sha256":meta["sha256"],"meter":"Luma PSNR from separately decoded Rec.709 RGB, cropped to 288 by 162","probes":results}
        (VIEW/("loupe-"+export+".json")).write_text(json.dumps(details,indent=2)+"\n",encoding="utf-8")
        print(export,"PSNR","mean",round(float(np.mean([v["y_psnr"] for v in results.values()])),2),
              "low",min(v["y_psnr"] for v in results.values()),flush=True)
    else:print(export,"fixed details",len(points),flush=True)


if __name__=="__main__":
    if "landing" in sys.argv:
        from inkbeats import test,tolerance
        from proofplates import compact
        tolerance()
        compact("contact",["long","press"],[1150,1154,1157,1161,1163,1164,1166,1170],
            test,(272,301,1507,739),218,focus=[1164])
        compact("contact-e",["long","press"],[2253,2257,2260,2262,2264,2266],
            test,(262,3,1118,373),278,focus=[2264])
        make()
    else:
        make(sys.argv[1] if len(sys.argv)>1 else "drawing")
