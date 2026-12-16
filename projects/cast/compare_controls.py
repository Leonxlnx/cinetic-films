"""Static verification crops. Private source study only, no source frames in film."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import json,sys
import cv2
cv2.setNumThreads(1)
import numpy as np
from PIL import Image,ImageDraw
from ray import *
from atlas import Sheet


def one(kind,source,origin,windows):
    sheet=Sheet(1536,990)
    c=sheet.start(0x191919)
    c.save()
    c.resetMatrix()
    p=Place(18,20,2)
    if kind=="edit":snippet(c,p,keyword="")
    elif kind=="history":history(c,p)
    elif kind=="search":command(c,p,"","mail")
    else:raise ValueError(kind)
    c.restore()
    sim=sheet.image()
    photo=Image.open(ROOT/"ref"/source).convert("RGB")
    pairs=[]
    for name,l,u,r,d in windows:
        def bounds(x,y):
            return x+2*l,y+2*u,x+2*r,y+2*d
        pair=[photo.crop(bounds(*origin)),sim.crop(bounds(18,20))]
        pairs.append((kind+" · "+name,pair))
    return pairs


def compare():
    options=[
        ("edit","snippet.png",(250,150),(
          ("submit",587,422,750,475),("command",0,423,162,475),
          ("keyword",374,218,702,302),("field controls",48,302,370,350))),
        ("history","raycast-mac-clipboard-history-dark.png",(410,250),(
          ("query",6,10,277,57),("line",6,66,280,134))),
        ("search","raycast-mac-root-search-dark.png",(410,250),(
          ("icon and query",2,3,308,61),)),
    ]
    pairs=[]
    for item in options:
        pairs.extend(one(*item))
    width=max(pair[0].width for n,pair in pairs)
    height=sum(pair[0].height+22 for n,pair in pairs)
    grid=Image.new("RGB",(2*width+24,height+8),(44,44,44))
    label=ImageDraw.Draw(grid)
    y=8
    for name,pair in pairs:
        for j,im in enumerate(pair):
            x=8+(width+8)*j
            grid.paste(im,(x,y))
            label.text((x+1,y+im.height+2),("Private measurement" if j==0 else "Reconstruction")+"  "+name,fill=(210,212,214))
        y+=pair[0].height+22
    grid.save(ROOT/"review"/"controls-study.png")
    from proofplates import compact,signature_film
    compact("product",["submit"],[1444,1458,1472,1498],lambda c,t,o:signature_film(c,t,mode="leaflet"),
            (388,354,1532,888),310,focus=[1498])


if __name__=="__main__":
    compare()
    if "cost" in sys.argv:
        import meter
        meter.main("exposure-initial")
