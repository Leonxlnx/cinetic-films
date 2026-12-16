"""Gate-only native trials of two particularly vulnerable joins."""
from common import *
from PIL import Image,ImageDraw
import json
import exposure as exp
import numpy as np
from bisect import bisect_right

DARK=(26,31,43)
LIGHT=(208,218,237)

def native_words(render):
    picks=[899,900,904,908,910,911,912,913,914,915,916,917,918,919,920,922,924,926,928,930,932,934,937,942]
    # Before and after every other column. Both use a native 1:1 crop.
    sheet=Image.new('RGB',(4*398,len(picks)//2*118),DARK)
    pen=ImageDraw.Draw(sheet)
    stats=[]
    for i,f in enumerate(picks):
        for j in [0,1]:
            render.film.binding.polish=bool(j)
            tile=render.rgb(f)[491:589,765:1159,:]
            x=398*(2*(i%2)+j);y=118*(i//2)
            sheet.paste(Image.fromarray(tile),(x,y))
            ink=np.mean(tile,axis=2)<119
            # The measured gap finishes at x=955. A 13 px reserve in the
            # space should remain white at the darkest point of the press.
            gap=int(ink[:,938-765:951-765].sum())
            # The dot over the i and the right-hand r should remain solid.
            dot=int(ink[503-491:524-491,1024-765:1039-765].sum())
            shoulder=int(ink[520-491:543-491,998-765:1024-765].sum())
            stats.append(dict(frame=f,variant=j,gap=gap,dot=dot,shoulder=shoulder))
            pen.text((x+4,y+100),f'{f:04d}   {("A","B")[j]}   gap pixels {gap}    dot {dot}    shoulder {shoulder}',fill=LIGHT)
    sheet.save(P/'native-press.png')
    (P/'native-press.json').write_text(json.dumps(stats,indent=2),encoding='utf8')
    render.film.binding.polish=True
    print('Native type proof',min(s['dot'] for s in stats if s['variant']==1),
          max(s['gap'] for s in stats if s['variant']==1),flush=True)

def native_light(render):
    start=1259;end=1333
    picks=[1261,1266,1279,1291,1304,1312,1317,1326]
    saved=exp.SHUTTERS.copy()
    rows=(334,582,820)
    strip=Image.new('RGB',(1920,6*((end-start)*3+20)),DARK)
    crops=Image.new('RGB',(2*705,len(picks)*197),DARK)
    bars=ImageDraw.Draw(strip)
    pen=ImageDraw.Draw(crops)
    for j in (0,1):
        render.film.binding.polish=bool(j)
        exp.SHUTTERS[:]=saved
        if not j:
            for a,n,t in [(1265,4,.358),(1288,6,.317)]:
                exp.SHUTTERS[bisect_right(exp.STARTS,a)-1]=(a,n,t)
        for f in range(start,end):
            rgb=render.rgb(f)
            for i,line in enumerate(rows):
                y=(2*i+j)*((end-start)*3+20)
                if f==start:
                    bars.text((9,y+3),f'{("A","B")[j]}   native y = {line}    f{start} to f{end-1} moving down',fill=LIGHT)
                tile=Image.fromarray(rgb[line:line+1]).resize((1920,3),Image.Resampling.NEAREST)
                strip.paste(tile,(0,y+20+(f-start)*3))
            if f in picks:
                row=picks.index(f)
                cx=1378 if f<1300 else 1096
                tile=Image.fromarray(rgb[412:587,cx-351:cx+351,:])
                xx=j*705;yy=row*197
                crops.paste(tile,(xx,yy))
                pen.text((xx+4,yy+177),f'{f:04d}   {("A","B")[j]}   x {cx-351} to {cx+350}',fill=LIGHT)
            if f%15==0:guard.budget(D,10)
        print('Native reflection proof',j,flush=True)
    exp.SHUTTERS[:]=saved
    render.film.binding.polish=True
    strip.save(P/'native-rails.png')
    crops.save(P/'native-light.jpg',quality=97,subsampling=0)
def check():
    if (P/'native-rails.png').exists():return
    render=exp.Exposure(1920,quality=2,study=False,samples=4)
    try:
        native_words(render)
        native_light(render)
    finally:render.release()
if __name__=='__main__':check()
