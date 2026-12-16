"""Same native frames, unbroken cadence, two substantially different summit lenses."""
from pathlib import Path
import argparse,sys,json
from master import call,ROOT,prove,digest
from time import perf_counter as clock
V=ROOT/'review'
C=ROOT/'cache'
FF=('ffmpeg','-hide_banner','-v','error','-y','-threads','2','-filter_threads','2','-filter_complex_threads','2')
def join(picture,mix,out,o):
    af=f'atrim=start_sample={o.first*800}:end_sample={o.last*800},asetpts=N/SR/TB'
    call(*FF,'-i',picture,'-i',mix,'-map','0:v','-map','1:a','-c:v','copy',
         '-af',af,'-c:a','aac','-b:a','256k','-ac','2','-ar','48000','-movflags','+faststart',out)
    return prove(out,o.last-o.first,o.width)
def pair(a,b,out):
    d='scale=640:360:flags=lanczos+accurate_rnd,setsar=1'
    tags='format=yuv420p,setparams=field_mode=prog:range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    vf=f'[0:v]{d}[a];[1:v]{d}[b];[a][b]hstack=inputs=2,{tags}[stacked]'
    call(*FF,'-i',a,'-threads','2','-i',b,'-filter_complex',vf,'-map','[stacked]','-map','1:a',
         '-c:v','libx264','-preset','fast','-crf','15','-threads','4','-c:a','copy','-movflags','+faststart',out)
def run(o):
    before=C/'v2b-mix.wav'
    after=C/f'{o.key}-mix.wav'
    if not after.exists():
        call(sys.executable,'-u',ROOT/'score.py','--out',after)
    records=[]
    scored=[]
    for name,lens,mix in [('panorama',0,before),('summit',o.lens,after)]:
        pic=C/f'{o.key}-{name}-{o.width}.mp4'
        out=V/f'{o.key}-{name}-{o.width}.mp4'
        t0=clock()
        if not o.remux:
            from render import encode
            o.variant=lens
            o.out=pic
            o.fps=60
            encode(o)
        record=join(pic,mix,out,o)
        scored.append(out)
        record.update(name=name,lens=lens,first=o.first,last=o.last,master_hz=60,mix=digest(mix),
                      elapsed_s=round(clock()-t0,3))
        records.append(record)
        print(name,record['elapsed_s'],'seconds',flush=True)
    pair(*scored,V/f'{o.key}-pair-360.mp4')
    (V/f'{o.key}-pair.json').write_text(json.dumps(records,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--key',default='v3c')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--shutter',type=float,default=152.)
    p.add_argument('--first',type=int,default=2073)
    p.add_argument('--last',type=int,default=2373)
    p.add_argument('--lens',type=int,default=7)
    p.add_argument('--remux',action='store_true')
    run(p.parse_args())

