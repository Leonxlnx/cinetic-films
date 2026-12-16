"""Build a compact timing board. Decode in sequence when a movie is supplied."""
from paths import *
from PIL import Image,ImageDraw,ImageFont
from clockwork import *
import argparse
from math import ceil
KEYS=(.19,1.22,3.2,5.31,6.39,9.18,11.86,14.12,18.54,21.3,25.83,27.73,30.14,33.18,38.75,41.88,43.68,46.76,48.51,50.,53.42,54.45,55.16,57.56,62.2,65.35,69.14,72.04,74.9,76.34,78.55,81.89,83.82,86.79,88.13,90.13,91.87,93.21,95.1)
def board(path,out,keys,width=528,cols=3,tag='WAVE 01'):
    if not path:
        pairs=[(b,Image.open(F/f'b{b:g}.png').convert('RGB')) for b in keys if (F/f'b{b:g}.png').exists()]
    elif rec709(path):
        # Preserve the master matrix for the color board as well as the cover.
        from poster import selected
        positions=[round(b*T*FPS) for b in keys]
        frames={}
        for f,im in selected(path,sorted(set(positions))):
            im.thumbnail((width,width*9//16),Image.Resampling.LANCZOS)
            frames[f]=im
        pairs=[(b,frames[f]) for b,f in zip(keys,positions)]
    else:
        pairs=[]
        reader=cv.VideoCapture(str(path),cv.CAP_FFMPEG,[cv.CAP_PROP_N_THREADS,2])
        rate=reader.get(cv.CAP_PROP_FPS);i=0
        for b in keys:
            f=round(b*T*rate)
            guard.budget(ROOT)
            while i<=f:
                if not reader.grab():raise RuntimeError('Missing proof frame '+str(f))
                i+=1
            ok,data=reader.retrieve()
            if not ok:raise RuntimeError('Cannot decode frame '+str(f))
            im=Image.fromarray(cv.cvtColor(data,cv.COLOR_BGR2RGB))
            im.thumbnail((width,width*9//16),Image.Resampling.LANCZOS)
            pairs.append((b,im))
        reader.release()
    s=24;h=width*9//16;rows=ceil(len(pairs)/cols)
    canvas=Image.new('RGB',(s+(width+s)*cols,100+(h+56)*rows),(35,35,35))
    draw=ImageDraw.Draw(canvas)
    title=ImageFont.truetype(str(A/'Jost620.ttf'),42)
    text=ImageFont.truetype(str(A/'Jost500.ttf'),18)
    draw.text((s,16),'One hit.   /   Ableton Live 13',font=title,fill=(245,244,238))
    draw.text((canvas.width-s,36),f'{tag}     /     123 BPM     /     {DURATION:.3f} s',font=text,fill=(255,188,12),anchor='ra')
    for j,(b,img) in enumerate(pairs):
        x=s+(j%cols)*(width+s);y=86+(j//cols)*(h+56)
        canvas.paste(img.resize((width,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x,y+h+6),f'{b*T:05.2f} s',font=text,fill=(198,198,193))
        draw.text((x+width,y+h+6),f'beat {b:g}',font=text,fill=(255,188,12),anchor='ra')
    canvas.save(out,quality=95,subsampling=0)
def rec709(path):
    from master import probe
    info=next(s for s in probe(path) if s['codec_type']=='video')
    return info['avg_frame_rate']=='60/1' and info.get('color_space')=='bt709'

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--movie')
    p.add_argument('--out',default='frames/wave1.jpg')
    p.add_argument('--tag',default='WAVE 01')
    p.add_argument('--keys',type=float,nargs='+')
    p.add_argument('--size',type=int,default=528)
    p.add_argument('--cols',type=int,default=3)
    a=p.parse_args()
    board(ROOT/a.movie if a.movie else None,ROOT/a.out,a.keys or KEYS,a.size,a.cols,a.tag)

