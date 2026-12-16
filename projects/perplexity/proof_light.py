"""Light treatment, alias control, clock-dependent letter spacing."""
from machine import *
import study,boards,film,opening,answer,computer
from PIL import Image
import time

def grade(p):
    def lit(s):
        study.POLISH=p
        study.draw(s)
    return lit
if __name__=="__main__":
    rd=film.Render(1280,2)
    try:
        cases=[(grade(v),t) for t in (1357,1387,1595,1756) for v in (0.,1.,2.)]
        boards.page(rd.ed,'shaft-b',cases,width=522,cols=3,native=[4,5,8,11])
        cells=[12,145,164,265,497,518,815,881]
        out=Image.new('RGB',(1152,4*324),(13,15,19))
        for k,pos in enumerate(cells):
            t=time.perf_counter()
            data=rd.compose(pos)
            im=Image.fromarray(data).convert('RGB')
            out.paste(im.resize((576,324),Image.Resampling.LANCZOS),(k%2*576,k//2*324))
            if k in (3,4):im.save('proofs/ink-b-%d.png'%pos)
            print(pos,'elapsed',round(1000*(time.perf_counter()-t)),heartbeat(),flush=True)
        out.save('proofs/ink-b.jpg',quality=96,subsampling=0)
    finally:
        rd.close()
