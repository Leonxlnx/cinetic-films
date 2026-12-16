"""Lay out all consecutive integer frames from a critical action."""
from cut import *
from PIL import ImageDraw
import argparse

def sheet(master,first,stop,path,width=304,columns=5,step=1,crop=None):
    idx=range(first,stop,step)
    h=round(width*9/16)
    if crop is not None:h=round(width*(crop[3]-crop[1])/(crop[2]-crop[0]))
    rows=math.ceil(len(idx)/columns)
    out=Image.new('RGB',(columns*(width+6)+6,rows*(h+25)+6),(12,13,16));draw=ImageDraw.Draw(out)
    for k,i in enumerate(idx):
        budget(HERE)
        f=master.frame(i/60)
        pic=Image.fromarray(np.ascontiguousarray(f))
        if crop is not None:pic=pic.crop(crop)
        x=6+k%columns*(width+6)
        y=6+k//columns*(h+25)
        out.paste(pic.resize((width,h),Image.Resampling.LANCZOS),(x,y))
        draw.text((x,y+h+3),f'{i}    {i/60:6.3f}',(204,205,212))
    out.save(CHECK/path,quality=95)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=576)
    p.add_argument('--samples',type=int,default=2)
    p.add_argument('--name',default='touch-b')
    p.add_argument('--range',type=int,nargs=3,action='append')
    args=p.parse_args()
    f=Film(args.width,args.samples)
    sets=args.range or [(416,446,2),(602,647,1),(647,692,1),(512,599,5),(702,797,5)]
    for j,(a,b,step) in enumerate(sets):
        sheet(f,a,b,f'{args.name}-{j}.png',step=step)
        print(j,a,b,flush=True)
