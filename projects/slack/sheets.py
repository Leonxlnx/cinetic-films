"""Inspect exact decoded frames. Source positions refer to the full 60 fps film.

FFmpeg decodes from one second before the first requested point. Selection
is based on absolute packet timestamps, retained across the accurate seek.
A display-matrix conversion to RGB happens before overlays or JPEG export.
"""
from pathlib import Path
import sys
import argparse
import json
import subprocess
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import numpy as np
from PIL import Image,ImageDraw
from hashlib import sha256
SOURCES={'blue':('proof/blue.mp4',1020),'preview':('preview.mp4',0),'master':('final.mp4',0)}
FLAGS=['-hide_banner','-v','error','-xerror','-nostdin','-threads','2','-filter_threads','1']
DECODE=('scale={0}:{1}:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp:'
        'in_range=tv:out_range=full:in_color_matrix=bt709,format=rgb24')
CACHE=D/'proof'

def open_frames(source,points,width=None,region=None):
    if not points or len(set(points))!=len(points):raise ValueError(points)
    film,first=SOURCES[source]
    movie=D/film
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0',
        '-show_streams','-of','json',str(movie)]))['streams'][0]
    assert info['time_base']=='1/60000' and info['start_pts']==0
    ww,hh=info['width'],info['height']
    frames=sorted(points)
    assert first<=frames[0]<=frames[-1]<first+int(info['nb_frames'])
    select='+'.join(f'eq(pts\\,{(f-first)*1000})' for f in frames)
    w=width or ww
    h=round(hh*w/ww)
    filtergraph='select='+select+','+DECODE.format(w,h)
    if region:
        x,y,cw,ch=region
        assert x>=0 and y>=0 and x+cw<=w and y+ch<=h
        filtergraph+=f',crop={cw}:{ch}:{x}:{y}'
        w,h=cw,ch
    seek=max(0,(frames[0]-first)//60-1)
    cmd=['ffmpeg',*FLAGS,'-copyts','-ss',str(seek),'-i',str(movie),'-map','0:v:0','-an',
         '-vf',filtergraph,'-fps_mode','passthrough','-frames:v',str(len(frames)),
         '-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    raw=subprocess.check_output(cmd)
    exact=len(frames)*w*h*3
    if len(raw)!=exact:raise RuntimeError('Frame count or format changed',len(raw),exact)
    return {f:Image.fromarray(row) for f,row in zip(frames,np.frombuffer(raw,'u1').reshape(-1,h,w,3))}

def sheet(source,name,points,width=390,cols=3,region=None):
    guard.budget(D,10)
    frames=open_frames(source,points,width,region)
    w,h=frames[points[0]].size
    gap,band=3,19
    board=Image.new('RGB',((w+gap)*cols-gap,(h+band)*((len(points)+cols-1)//cols)),(31,21,32))
    draw=ImageDraw.Draw(board)
    for i,f in enumerate(points):
        x=(i%cols)*(w+gap)
        y=(i//cols)*(h+band)
        board.paste(frames[f],(x,y))
        draw.text((x+4,y+h+3),f'{f}   {f/60:.3f} s',fill=(219,220,220))
    out=CACHE/(name+'.png')
    board.save(out,compress_level=2)
    return out

def poster():
    source=open_frames('master',[1148])[1148]
    rgb=sha256(source.tobytes()).hexdigest()
    mark=D/'poster.jpg'
    import io
    buf=io.BytesIO()
    source.save(buf,format='JPEG',quality=97,subsampling=0,optimize=True,progressive=True)
    data=buf.getvalue()
    if not mark.exists() or mark.read_bytes()!=data:mark.write_bytes(data)
    with Image.open(mark) as proof:
        assert proof.size==(1920,1080)
        difference=np.asarray(source).astype(float)-np.asarray(proof)
        psnr=20.*np.log10(255.)-10.*np.log10(np.mean(difference*difference))
    return dict(file=mark.name,frame=1148,source_pts=1148000,rgb_sha256=rgb,
                jpeg_bytes=mark.stat().st_size,sha256=sha256(mark.read_bytes()).hexdigest(),
                jpeg_psnr=round(float(psnr),3))

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('source',choices=SOURCES)
    ap.add_argument('name')
    ap.add_argument('frames',nargs='+',type=int)
    ap.add_argument('--width',type=int,default=390)
    ap.add_argument('--cols',type=int,default=3)
    ap.add_argument('--crop',type=int,nargs=4)
    a=ap.parse_args()
    print(sheet(a.source,a.name,a.frames,a.width,a.cols,a.crop))
