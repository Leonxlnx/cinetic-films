"""Read the copy at phone scale. Only the relevant region from a native
single-exposure drawing is retained. These contact sheets are private.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))


import math
from PIL import Image,ImageDraw
from atlas import Sheet
from last import signature_film
from ink import BLACK,PAPER


PHRASES=[
    ((2,8,83,87),[(540,290)]*4),
    ((162,163,254,306),[(540,296)]*4),
    ((320,332,349,391),[(540,282),(580,282),(605,282),(605,282)]),
    ((461,541,641,657),[(540,280),(427,280),(540,280),(540,280)]),
    ((1174,1193,1225,1242),[(540,360)]*4),
    ((1518,1580,1601,1747),[(267,218),(267,218),(267,218),(188,288)]),
]


def read(title,parts,w=398):
    entries=sum(len(line) for line,ranges in parts)
    if entries>24:raise ValueError("compact contact sheet only")
    height=sum(24+round(max(h for _,h in ranges)*w/1920) for line,ranges in parts)+8
    cols=max(len(line) for line,ranges in parts)
    out=Image.new("RGB",(cols*(w+7)+7,height),(60,60,61))
    draw=ImageDraw.Draw(out)
    y=7
    for line,ranges in parts:
        guard.budget(ROOT,10)
        for i,(f,(cy,h)) in enumerate(zip(line,ranges)):
            src=Sheet(1920,h)
            c=src.start()
            c.save()
            c.resetMatrix()
            c.translate(0,h/2-cy)
            signature_film(c,f,mode="leaflet")
            c.restore()
            height=round(h*w/1920)
            im=src.image().resize((w,height),Image.Resampling.LANCZOS)
            x=7+(w+7)*i
            out.paste(im,(x,y))
            draw.text((x+1,y+height+3),f"{f}    {f/60:.2f}",fill=(225,223,221))
        y+=24+round(max(h for _,h in ranges)*w/1920)
    out.save(ROOT/"review"/(title+".png"))
    print("read",entries,flush=True)


if __name__=="__main__":
    if "wire" in sys.argv:
        from proofplates import compact
        from wirelight import test
        compact("sound",["line","vellum","enamel","wire","lake"],[689,710,722,735,819],
                test,(1027,192,1853,525),312,focus=[722])
    read("sight",PHRASES)
