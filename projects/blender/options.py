"""Editorial comparison between a real Cycles refinement and the light rail."""
from pathlib import Path
import math,sys,os,json,argparse,time,functools
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import direction as D
import render
import numpy as np
from PIL import Image,ImageDraw
D.load(studio=False)
import showcase as V
from dataclasses import replace
ORIGINAL=D.REGISTRY.copy()

def variant(tag):
    if tag not in ('base','graphite','daylight','progressive'):raise ValueError(tag)
    D.REGISTRY.clear()
    D.REGISTRY.update(ORIGINAL)
    if tag=='base':return
    for f,fn in V.PROGRAM.items():
        scene=ORIGINAL[f]
        if f<1966 and tag=='progressive':continue
        if f>=1966:
            fn=functools.partial(fn,night=1. if tag=='graphite' else 0.)
        D.REGISTRY[f]=replace(scene,fn=fn)

def compare(name,frames,width=896,n=7):
    base=P/'proofs'/render.entry(name)
    base.mkdir(parents=True,exist_ok=True)
    tags=('base','daylight','graphite')
    for tag in tags:(base/tag).mkdir(exist_ok=True)
    frames=sorted(set(frames))
    w,h=528,297
    tick=0
    before=time.perf_counter()
    with D.Director(width) as director:
        for index in range(0,len(frames),7):
            group=frames[index:index+7]
            strip=Image.new('RGB',(3*(w+4)-4,len(group)*(h+19)),(13,13,13))
            labels=ImageDraw.Draw(strip)
            for i,f in enumerate(group):
                guard.budget(P,10)
                for j,tag in enumerate(tags):
                    variant(tag)
                    image=director.shoot(f,force_n=n)
                    im=Image.fromarray(image).convert('RGB')
                    im.save(base/tag/f'{f:04d}.png',compress_level=2)
                    x=j*(w+4);y=i*(h+19)
                    strip.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
                    labels.text((x+4,y+h+1),f'{f:04d}  {tag}',fill=(221,221,221))
                    tick+=1
                print(f,round(time.perf_counter()-before,2),'s',flush=True)
            strip.save(base/f'comparison-{index//7+1}.jpg',quality=96,subsampling=0)
        print(guard.report(P))
    print(tick,'views in',round(time.perf_counter()-before,2),'s')

def reel(name,tag,width=896,a=1885,b=2212,q=.44,source='sampling-A'):
    from mix import build
    variant(tag)
    plates={}
    if tag=='progressive':
        path=P/'proofs'/render.entry(source)
        report=json.loads((path/'source.json').read_text(encoding='utf-8-sig'))
        if report['size']!=[width,width*9//16]:raise ValueError(report['size'])
        for frame,g in zip([1966,1970,1976],report['images']):
            source=path/g['file']
            if render.signature(source)!=g['sha256']:raise ValueError(source)
            plates[frame]=np.asarray(Image.open(source).convert('RGBA'))
        # This version shows all three real sample budgets, each on its native
        # raster. It never stretches a still from another output resolution.
    base=D.Director
    class Trial(base):
        def shoot(self,f,*args,**kwargs):
            if plates and 1966<=f<1986:
                return plates[max(v for v in plates if f>=v)]
            return super().shoot(f,*args,**kwargs)
    D.Director=Trial
    try:
        render.render(name,a,b,width,q,crf=14.75,preset='veryfast',force_cuts=True)
    finally:D.Director=base
    build(name,a,b)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('mode',choices=('compare','base','daylight','graphite','progressive'))
    parser.add_argument('name')
    parser.add_argument('frames',nargs='*',type=int)
    parser.add_argument('-w','--width',type=int,default=896)
    parser.add_argument('-n','--samples',type=int,default=7)
    parser.add_argument('-q','--quality',type=float,default=.39)
    parser.add_argument('--source',default='sampling-A')
    choice=parser.parse_args()
    if choice.mode=='compare':compare(choice.name,choice.frames,choice.width,choice.samples)
    else:
        start,end=choice.frames or [1885,2212]
        reel(choice.name,choice.mode,choice.width,start,end,choice.quality,choice.source)
