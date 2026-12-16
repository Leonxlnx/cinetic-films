"""Look development at the actual frame times used in the film."""
from pathlib import Path
import math,sys,time,json,argparse,importlib
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import direction as D
from PIL import Image,ImageDraw

def study():
    q=argparse.ArgumentParser()
    q.add_argument('name')
    q.add_argument('frames',nargs='+')
    q.add_argument('-w','--width',type=int,default=960)
    q.add_argument('-n','--samples',type=int,default=3)
    q.add_argument('-t','--thumb',type=int,default=432)
    q.add_argument('-g','--grid',type=int,default=4)
    q.add_argument('--freeze',action='store_true')
    q.add_argument('--sheet-only',action='store_true')
    args=q.parse_args()
    D.load()
    target=(P/'proofs'/args.name).resolve()
    if not target.is_relative_to(P/'proofs'):raise ValueError(target)
    target.mkdir(exist_ok=True,parents=True)
    guard.budget(P,10)
    frames=[]
    for group in args.frames:
        if '-' in group:
            start,end,step=map(int,group.split('-'))
            frames.extend(range(start,end+1,step))
        else:frames.append(int(group))
    frames=sorted(set(frames))
    w=args.thumb;h=round(args.thumb*9/16)
    cols=min(args.grid,len(frames));rows=math.ceil(len(frames)/cols)
    canvas=Image.new('RGB',(cols*(w+4)-4,rows*(h+17)-2),(15,15,15))
    labels=ImageDraw.Draw(canvas)
    s=time.perf_counter()
    timing={}
    with D.Director(args.width) as lens:
        for i,f in enumerate(frames):
            if i%10==0:guard.budget(P,10)
            t=time.perf_counter()
            a=lens.shoot(f,still=args.samples if args.freeze else 0,force_n=args.samples)
            timing[f]=round(time.perf_counter()-t,4)
            shot=Image.fromarray(a).convert('RGB')
            if not args.sheet_only:shot.save(target/(f'{f:04d}'+'.png'),compress_level=2)
            xx=(i%cols)*(w+4);yy=(i//cols)*(h+17)
            canvas.paste(shot.resize((w,h),Image.Resampling.LANCZOS),(xx,yy))
            labels.text((xx+4,yy+h+1),f'{f:04d}  {f/60:05.2f}s   '+D.find(f).action,fill=(220,221,222))
            if i%8==0:print(f,'seconds',timing[f],flush=True)
        print(guard.report(P))
    canvas.save(target/'sheet.jpg',quality=95,subsampling=0)
    print('Total',round(time.perf_counter()-s,3),'Mean render',round(sum(timing.values())/len(timing),3))
    (target/'timing.json').write_text(json.dumps(timing,indent=2))
if __name__=='__main__':study()
