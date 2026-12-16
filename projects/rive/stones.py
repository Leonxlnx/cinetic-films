"""Unique native-pixel areas to preserve in a reduced delivery or gallery."""
from desk import *
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from math import ceil
WITNESSES=[
    'p counter',
    'opening aperture',
    'inter / active',
    'pull the vertex',
    'scrub the keys',
    'press',
    'Connect',
    'join at Press',
    'double t',
    'live position',
    'type and bass',
    'pause to play',
    'h into H',
    'r and i listen',
    'iv under the cut'
]
def proof(j,path):
    import witness
    original=read(D/'details.json')
    samples={f:(x,y,what) for (f,x,y),what in zip(original,WITNESSES,strict=True) if j.start<=f<j.stop}
    seq=sorted(samples.keys())
    sections=[(i-j.start,i-j.start+1) for i in seq]
    width=360 if j.name=='final' else 320
    height=232 if j.name=='final' else 212
    perline=3 if j.name=='trial' else 5
    scale=j.h/1080
    font=ImageFont.truetype(str(A/'Inter.ttf'),14)
    out=Image.new('RGB',(perline*(width+6)+6,ceil(len(seq)/perline)*(height+32)+6),'#252529')
    pen=ImageDraw.Draw(out)
    record=[]
    for i,(f,pic) in enumerate(zip(seq,witness.decoded_frames(path,j.w,j.h,sections),strict=True)):
        cx,cy,label=samples[f]
        x=round(cx*scale)
        y=round(cy*scale)
        x0=min(j.w-width,max(0,x-width//2));y0=min(j.h-height,max(0,y-height//2))
        part=pic[y0:y0+height,x0:x0+width]
        ix=(i%perline)*(width+6)+6;iy=i//perline*(height+32)+6
        out.paste(Image.fromarray(part),(ix,iy))
        pen.text((ix+3,iy+height+6),f'{f:04d}    {label}','white',font=font)
        diff=(part.max(axis=(0,1))-part.min(axis=(0,1))).tolist()
        record.append(dict(frame=f,point=[x,y],label=label,crop=[x0,y0,width,height],delta=diff))
    out.save(P/(j.name+'-contacts.png'))
    return record
def source():
    """Disjoint, unencoded graphic contact sheet at the proposed native positions."""
    from film import Renderer
    import vector
    W=318;H=220
    p=Renderer()
    canvas=Image.new('RGB',(5*(W+4)+4,3*(H+28)+4),'#26252a')
    pen=ImageDraw.Draw(canvas);font=ImageFont.truetype(str(A/'Inter.ttf'),13)
    for i,(f,x,y) in enumerate(read(D/'details.json')):
        ax=i%5*(W+4)+4;ay=i//5*(H+28)+4
        yy=max(0,y-H//2);xx=max(0,x-W//2)
        image=p.exposed(f)[yy:yy+H,xx:xx+W,:3].copy()
        canvas.paste(Image.fromarray(image),(ax,ay))
        pen.text((ax+3,ay+H+3),f'{f:04d}    {WITNESSES[i]}','#e1e2ff',font=font)
    canvas.save(P/'contacts.png')
    guard.budget(D,10)
if __name__=='__main__':source()
