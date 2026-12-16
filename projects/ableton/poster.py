"""Exact decoded frames for the poster and a small set of alternatives."""
from pathlib import Path
import argparse,subprocess as sp
from paths import ROOT,F,guard
from clockwork import FPS,T,FRAMES
import master
from PIL import Image,ImageDraw,ImageFont

DEFAULT=102
POSITIONS=(1.03,3.47,5.73,21.85,27.59,54.31,62.12,83.48,89.76,91.64,92.09,95.42)
def selected(path,indices):
    spec=next(s for s in master.probe(path) if s['codec_type']=='video')
    w,h=spec['width'],spec['height']
    if spec['avg_frame_rate']!='60/1' or spec.get('color_space')!='bt709':raise ValueError('Use the 60 fps Rec. 709 encode.')
    if any(f<0 or f>=int(spec['nb_frames']) for f in indices):raise ValueError('Frame outside movie')
    rule='+'.join(f'eq(n\\,{i})' for i in indices)
    chain='select='+rule+',scale=in_color_matrix=bt709:in_range=tv:out_range=full,format=rgb24'
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','2','-filter_threads','1','-i',str(path),
         '-map','0:v:0','-an','-vf',chain,'-fps_mode','passthrough','-frames:v',str(len(indices)),
         '-threads','1','-pix_fmt','rgb24','-f','rawvideo','-']
    proc=sp.Popen(cmd,stdout=sp.PIPE)
    try:
        for i in indices:
            guard.budget(ROOT)
            data=proc.stdout.read(w*h*3)
            if len(data)!=w*h*3:raise RuntimeError('No picture at frame '+str(i))
            yield i,Image.frombytes('RGB',(w,h),data)
    finally:
        proc.stdout.close()
        if proc.wait():raise RuntimeError('Frame decode failed.')
def make(path,out,frame,choices):
    if choices:
        n=416;h=n*9//16
        board=Image.new('RGB',(3*(n+12)+12,4*(h+42)+12),(25,25,26))
        brush=ImageDraw.Draw(board)
        font=ImageFont.truetype(str(ROOT/'assets'/'Jost500.ttf'),18)
        for k,(f,img) in enumerate(selected(path,sorted(round(t*T*FPS) for t in POSITIONS))):
            a=12+k%3*(n+12)
            b=12+k//3*(h+42)
            board.paste(img.resize((n,h),Image.Resampling.LANCZOS),(a,b))
            brush.text((a,b+h+4),f'Frame {f}     /     {f/FPS:.2f} s',font=font,fill=(245,216,157))
        board.save(out,quality=96,subsampling=0)
    else:
        for n,img in selected(path,[frame]):
            if img.size!=(1920,1080):raise RuntimeError('Make the poster from the full-size master')
            img.save(out,quality=98,subsampling=0,optimize=True)
    print(out,flush=True)
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--movie',default='final.mp4')
    args.add_argument('--out')
    args.add_argument('--frame',type=int,default=DEFAULT)
    args.add_argument('--choices',action='store_true')
    a=args.parse_args()
    file=(ROOT/a.movie).resolve()
    out=(ROOT/(a.out or ('frames/posters.jpg' if a.choices else 'poster.jpg'))).resolve()
    if not (out.is_relative_to(ROOT) and file.is_relative_to(ROOT) and out.suffix.lower() in ('.jpg','.jpeg')):
        raise ValueError('Choose a project-local movie and JPEG path')
    make(file,out,a.frame,a.choices)

