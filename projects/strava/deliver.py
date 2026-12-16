"""Assemble a silent picture cut and its own score. Pull the board from the encoded file."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(2)
import subprocess as sp
from math import *
from PIL import Image,ImageDraw,ImageFont
import json
from time import perf_counter as clock
import argparse
C=ROOT/'cache'
V=ROOT/'review'
FPS=60
B=60./132.
FRAMES=round(98.*FPS*B)
SAMPLES=FRAMES*800
frames=[.51,2.7,5.63,9.3,11.4,14.4,16.91,20.44,25.9,27.,29.9,32.2,35.9,36.26,37.4,41.4,46.6,48.36,49.94,53.,56.,58.5,61.,64.6,67.,69.71,71.,74.,78.,82.54,86.8,94.]
def mux(picture,mix,dest):
    cmd=['ffmpeg','-hide_banner','-v','error','-nostdin','-threads','2','-i',str(picture),'-threads','2','-i',str(mix),
        '-map','0:v:0','-map','1:a:0','-filter_threads','1','-af',f'atrim=end_sample={SAMPLES}',
        '-map_metadata','-1','-map_chapters','-1','-c:v','copy','-c:a','aac','-b:a','256k','-ar','48000','-ac','2',
        '-threads','2','-metadata','title=Strava Flyover | Stelvio','-movflags','+faststart','-y',str(dest)]
    sp.run(cmd,check=True)
    spec=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,width,height,pix_fmt,color_space,color_transfer,color_primaries,r_frame_rate,sample_rate,channels,nb_frames,duration:format=duration','-of','json',str(dest)]))
    print(dest.name,spec,flush=True)
    assert int(spec['streams'][0]['nb_frames'])==FRAMES
    assert spec['streams'][0]['r_frame_rate']=='60/1'
    assert spec['streams'][1]['sample_rate']=='48000'
    (V/(dest.stem+'-media.json')).write_text(json.dumps(spec,indent=2),'utf8')
    return spec
def board(source,dest,bars=frames,w=336,cols=4):
    h=w*9//16
    row_h=h+28
    gap=8
    pad=16
    h0=74
    canvas=Image.new('RGB',(2*pad+cols*w+(cols-1)*gap,h0+ceil(len(bars)/cols)*row_h+pad),(15,19,21))
    pen=ImageDraw.Draw(canvas)
    heading=ImageFont.truetype(str(ROOT/'assets'/'Drive.ttf'),43)
    caption=ImageFont.truetype(str(ROOT.parent/'assets'/'Semibold.ttf'),13)
    pen.text((pad,10),'STELVIO',fill=(255,93,15),font=heading)
    pen.text((pad+143,29),'Strava Flyover',fill=(244,244,238),font=caption)
    pen.text((canvas.width-pad,29),f'{FRAMES/FPS:.2f} s   /   {FRAMES} frames   /   {FPS} fps',fill=(197,200,191),font=caption,anchor='ra')
    keys={round(k*B*FPS):i for i,k in enumerate(bars)}
    select='+'.join(f'eq(n\\,{k})' for k in keys)
    cmd=['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','2','-i',str(source),'-an','-filter_threads','2',
         '-vf',f'select={select},scale={w}:{h}:flags=lanczos:in_color_matrix=bt709','-fps_mode','passthrough',
         '-threads','2','-f','rawvideo','-pix_fmt','rgb24','-']
    with sp.Popen(cmd,stdout=sp.PIPE) as p:
        for index,j in keys.items():
            guard.budget(ROOT)
            data=p.stdout.read(w*h*3)
            if len(data)!=w*h*3:raise IOError(index)
            r,c=divmod(j,cols)
            x=pad+c*(w+gap)
            y=h0+r*row_h
            frame=Image.frombytes('RGB',(w,h),data)
            canvas.paste(frame,(x,y))
            pen.text((x+1,y+h+4),str(index).zfill(4),fill=(160,160,156),font=caption)
            pen.text((x+w-1,y+h+4),f'{index/FPS:.2f} s',fill=(245,244,239),font=caption,anchor='ra')
        if p.wait()!=0:raise RuntimeError('decode failed')
    canvas.save(dest,quality=95,subsampling=0)
    print(dest.name,canvas.size,flush=True)
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--picture',default='cache/v2-quiet.mp4')
    parser.add_argument('--mix',default='cache/v2-mix.wav')
    parser.add_argument('--out',default='review/strava-v2.mp4')
    parser.add_argument('--board-only',action='store_true')
    args=parser.parse_args()
    guard.budget(ROOT)
    start=clock()
    out=ROOT/args.out
    if not args.board_only:mux(ROOT/args.picture,ROOT/args.mix,out)
    board(out,V/(out.stem+'-board.jpg'))
    print('Completed in',round(clock()-start,1),flush=True)
if __name__=='__main__':main()
