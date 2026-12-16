from pathlib import Path
import sys,time
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from typecase import *
import interface as ui,threads as th,sheet as grid,blocking
import json
def states():
    times=[23.061,23.235,23.431,23.598,23.634,23.747,23.781,23.841,23.977,24.035,24.193,24.467]
    w=322;h=181
    board=Image.new('RGB',(3*w+8,4*h+12),0x212121)
    for j,t in enumerate(times):
        pg,c=sheet(1920.,1080.,.3333333333)
        c.translate(960.,540.)
        if t<15.:ui.query(c,t)
        else:ui.response(c,t)
        board.paste(Image.fromarray(pixels(pg)).resize((w,h),Image.Resampling.LANCZOS),(j%3*(w+4),j//3*(h+4)))
    board.save(D/'cache/cursorB.png')
def inspect():
    data=blocking.inspect()
    (D/'cache/geometry.json').write_text(json.dumps(data,indent=2),'utf8')
    for s,k in data['clicks'].items():print(s,k['minimum_inset_px'])
    for s,d in data['frames'].items():print(s,d['smallest_cap_at_360px'])
if __name__=='__main__':
    now=time.monotonic();states();inspect()
    print(round(time.monotonic()-now,3),flush=True)
