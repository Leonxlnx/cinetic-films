"""Canvas, colour and still proof helpers. Position arguments are native frame indices."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from ink import *
import numpy as np
from PIL import Image,ImageDraw


class Sheet:
    def __init__(self,width=1920,height=1080):
        self.w,self.h=width,height
        self.a=np.empty((height,width,4),dtype=np.uint8)
        self.s=skia.Surface(self.a,colorType=skia.kBGRA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
        self.c=self.s.getCanvas()
        self.c.scale(width/W,height/H)
        self.c.save()

    def start(self,col=BLACK):
        self.c.restoreToCount(2)
        self.c.clear(argb(col))
        return self.c

    def finish(self):
        if self.c.getSaveCount()!=2:
            raise RuntimeError(f"Unmatched drawing state {self.c.getSaveCount()}")
        return self.a

    def image(self):
        return Image.frombytes("RGB",(self.w,self.h),self.finish().tobytes(),"raw","BGRX")

    def save(self,name,quality=95):
        dst=ROOT/name
        dst.parent.mkdir(exist_ok=True,parents=True)
        self.image().save(dst,quality=quality,subsampling=0)


def specimen():
    s=Sheet(1440,810)
    c=s.start()
    rect(c,0,690,W,H,ink(PAPER))
    q=words("How short can an invite get?",133,maxw=1680)
    q.posed(960,177).draw(c)
    words("ggg",292,348,475).draw(c,RED)
    signature(c,1286,482,705)
    words("The Mac launcher",92,550,858,FIRM).draw(c,INK)
    words("Keyword",38,1501,858,UI_TEXT).draw(c,INK)
    on=words("Friday at 6",48,335,988,UI).draw(c,INK)
    line(c,810,995,840,970,BLACK,2.1)
    c.drawCircle(1441,990,16,linear((1425,972),(1457,1006),[(0,RED),(1,RUST)]))
    symbol(c,1690,988,54)
    print("sample geometry",q.size,q.box,q.part("get?").box,q.part("g").box)
    print("press edges", [bounds(p) for p in original("raycast-wordmark-dark.svg")])
    print("transformed",bounds(q.screenpath()))
    s.save("review/specimen.png")


if __name__=="__main__":
    specimen()
