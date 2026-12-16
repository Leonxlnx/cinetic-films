from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import interface as ui,gemini as g
from typecase import *
import inspect,time
def variant(size,weight):
    body=inspect.getsource(ui.response).replace('18.6,426',f'{size},{weight}').replace('18.6*z,426',f'{size}*z,{weight}')
    body=body.replace('18.6,563',f'{size},563')
    gbl=vars(ui).copy();exec(body,gbl)
    return gbl['response']
now=time.monotonic();w=354;h=199
q=Image.new('RGB',(3*w+10,h*4+15),0x212121)
for i,(sz,wt) in enumerate(((18.6,426),(19.5,454),(20.3,482))):
    draw=variant(sz,wt)
    for j,time_ in enumerate((20.888,21.983,23.115,24.45)):
        p,c=sheet(1920.,1080.,.5)
        c.translate(960.,540.);draw(c,time_)
        q.paste(Image.fromarray(pixels(p)).resize((w,h),Image.Resampling.LANCZOS),(i*(w+5),j*(h+5)))
q.save(D/'cache/table-read.png')
print(round(time.monotonic()-now,3))
