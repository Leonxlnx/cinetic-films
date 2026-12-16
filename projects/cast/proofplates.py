"""Small still comparisons for optical and typographic decisions."""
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
from ink import *
from cuts import triple
import commands


def compact(title,options,probes,draw,bounds,width=272,focus=()):
    if len(options)*len(probes)>25:raise ValueError("compact boards only")
    x,y,r,d=bounds
    scaled=min(1.,width/(r-x))
    height=round((d-y)*scaled)
    grid=Image.new("RGB",(len(probes)*(width+6)+6,len(options)*(height+22)+6),(49,49,50))
    labels=ImageDraw.Draw(grid)
    folder=ROOT/"review"
    folder.mkdir(exist_ok=True)
    s=Sheet(r-x,d-y)
    for i,op in enumerate(options):
        guard.budget(ROOT,10)
        for j,t in enumerate(probes):
            c=s.start()
            c.save()
            c.resetMatrix()
            c.translate(-x,-y)
            draw(c,t,op)
            c.restore()
            pic=s.image()
            if t in focus:pic.save(folder/f"{title}_{op}_{t}.png")
            where=(6+(width+6)*j,6+(height+22)*i)
            grid.paste(pic.resize((width,height),Image.Resampling.LANCZOS),where)
            labels.text((where[0]+2,where[1]+height+1),f"{op}    {t}",fill=(200,202,202))
    grid.save(folder/f"{title}.jpg",quality=95,subsampling=0)
    print(title,len(options)*len(probes),flush=True)


def handoff(c,t,op):
    c.clear(argb(BLACK))
    r=commands.left_draft(c,t)
    if t>=664:commands.program(c,t)
    commands.half_phrase(c,t,r,op)


def question(c,t,op):
    triple(c,t,"light",op)


if __name__=="__main__":
    if sys.argv[1]=="glyph":
        compact("glyph",["last","white","none"],[103,112,117,122,131,138],question,(504,238,1416,853),232)
        compact("touch",["last","white"],[140,144,146,148,150,152],question,(80,290,1300,795),250)
        compact("crease",["plain","seam","crease"],[658,660,662,664,666,670],handoff,(284,405,1316,748),259)
        compact("word",["full"],[0,4,8,11,82,88],lambda c,t,o:signature_film(c,t),(80,334,1840,728),260)
    elif sys.argv[1]=="counter":
        compact("contact",["soft","imprint","rush"],[1924,1927,1929,1931,1933,1935,1938],
                lambda c,t,o:signature_film(c,t,mode=o),(222,389,1698,882),238,focus=[1929,1933])
        compact("long_contact",["soft","imprint","rush"],[2362,2366,2369,2372,2376,2380,2384],
                lambda c,t,o:signature_film(c,t,mode=o),(148,508,1772,996),238)
    elif sys.argv[1]=="hinges":
        compact("wing",["soft","spool","leaflet"],[1925,1928,1930,1932,1934,1936,1940],
                lambda c,t,o:signature_film(c,t,mode=o),(222,389,1698,882),238,focus=[1932,1934])
        compact("second_wing",["soft","spool","leaflet"],[2362,2366,2369,2372,2376,2380,2384],
                lambda c,t,o:signature_film(c,t,mode=o),(148,508,1772,996),238)
    else:
        raise ValueError(sys.argv[1])
