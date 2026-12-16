"""Read the actual encoded plate in BT.709 and sample specific cut points."""
from pathlib import Path
import math,sys,subprocess,json,argparse
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import numpy as np
from PIL import Image,ImageDraw

def parse(groups):
    out=[]
    for group in groups:
        if '-' in group:
            start,end,step=map(int,group.split('-'))
            out.extend(range(start,end+1,step))
        else:out.append(int(group))
    return sorted(set(out))
def study(movie,folder,frames,start=0,width=432,cols=4,crop=None,stills=False,stamp=True):
    path=(P/movie).resolve()
    target=(P/'proofs'/folder).resolve()
    if not path.is_relative_to(P) or not target.is_relative_to(P/'proofs'):raise ValueError(movie)
    target.mkdir(exist_ok=True,parents=True)
    stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
             '-show_entries','stream=width,height,avg_frame_rate,nb_frames,duration',
             '-of','json',str(path)]))['streams'][0]
    W,H=int(stream['width']),int(stream['height'])
    rate=stream['avg_frame_rate'];count=int(stream['nb_frames'])
    if rate!='60/1' or min(frames)<start or max(frames)>=start+count:raise ValueError(stream)
    base=min(frames)//60*60
    base=max(base,start)
    last=max(frames)
    args=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-ss',str((base-start)/60),
          '-i',str(path),'-map','0:v:0','-an','-sn','-dn','-filter_threads','2']
    chain=[f'select='+'+'.join('eq(n\\,'+str(f-base)+')' for f in frames)]
    if crop:
        cx,cy,w,h=crop
        left=round(max(0,min(W-w,cx-w/2))/2)*2
        top=round(max(0,min(H-h,cy-h/2))/2)*2
        chain+=[f'crop={w}:{h}:{left}:{top}']
        W,H=w,h
    if not stills and width<W:
        factor=width/W
        rw=width;rh=round(H*factor)
    else:rw=W;rh=H
    chain+=[f'scale={rw}:{rh}:in_range=tv:out_range=pc:in_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int','format=rgb24']
    args+=['-vf',','.join(chain),'-fps_mode','passthrough','-frames:v',str(len(frames)),
            '-f','rawvideo','-pix_fmt','rgb24','pipe:1']
    rows=math.ceil(len(frames)/cols);mw=width;mh=round(width*H/W)
    dy=17 if stamp else 3
    sheet=Image.new('RGB',(cols*(mw+3)-3,rows*(mh+dy)),(14,14,14))
    labels=ImageDraw.Draw(sheet)
    with subprocess.Popen(args,stdout=subprocess.PIPE) as pipe:
        for i,k in enumerate(frames):
            if i%12==0:guard.budget(P,10)
            block=pipe.stdout.read(rw*rh*3)
            if len(block)!=rw*rh*3:raise EOFError(k)
            shot=Image.frombytes('RGB',(rw,rh),block)
            if stills:shot.save(target/f'{k:04d}.png',compress_level=2)
            x=(i%cols)*(mw+3);y=(i//cols)*(mh+dy)
            if (mw,mh)!=shot.size:shot=shot.resize((mw,mh),Image.Resampling.LANCZOS)
            sheet.paste(shot,(x,y))
            if stamp:labels.text((x+4,y+mh+1),f'{k:04d}  {k/60:05.2f}s',fill=(219,219,219))
        if pipe.wait()!=0:raise ValueError('Decode failed')
    sheet.save(target/'sheet.jpg',quality=96,subsampling=0)
    print(target,len(frames),sheet.size)
if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('movie');q.add_argument('folder');q.add_argument('frames',nargs='+')
    q.add_argument('-s','--start',type=int,default=0)
    q.add_argument('-w','--width',type=int,default=432)
    q.add_argument('-c','--cols',type=int,default=4)
    q.add_argument('--crop',type=int,nargs=4)
    q.add_argument('--stills',action='store_true')
    ns=q.parse_args()
    ns.frames=parse(ns.frames)
    study(**vars(ns))

