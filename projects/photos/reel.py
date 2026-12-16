"""First light render driver. Absolute 60 Hz shutter, native film plane, chapter-safe output."""
from optics import *
import optics
import argparse, importlib, os, subprocess, json, time, gc, wave
from datetime import datetime, timezone

RATE=60
PLANE=(1920,1080)
FRAMES=2700
AUDIO_RATE=48_000
SDR=['-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
PIX='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
VUI='h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0'
def parse(s):
    out=[]
    for f in s.split(','):
        t=f.strip().split(':')
        if len(t)==1:out.append(int(t[0]))
        else:out.extend(range(*map(int,t)))
    return out

def stamp():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')

def board_frames(module,frames,name='tiles',width=480,cols=3,prelight=False):
    """Review raw camera frames. Contacts and timecodes exist solely on the review surface."""
    if width>1200 and len(frames)>8:
        raise ValueError('Keep contact sheets compact. Use --stills for native single frames.')
    optics.PRELIGHT=prelight
    cols=min(len(frames),cols)
    h=round(width*9/16)
    gap=6
    labelh=20
    hgrid=(h+gap+labelh)*math.ceil(len(frames)/cols)-gap
    sheet=sk.Surface((width+gap)*cols-gap,hgrid)
    c=sheet.getCanvas()
    c.clear(0xff17191b)
    p=Camera(width)
    for j,k in enumerate(frames):
        guard.budget(ROOT)
        module.scene(p,k)
        x=j%cols*(width+gap)
        y=j//cols*(h+gap+labelh)
        c.drawImage(p.snap(),x,y)
        with p.scope():
            t=typeset(f'{k:04}   {k//RATE:02}.{k%RATE:02}',400)
            c.save()
            c.translate(x+4,y+h+16)
            c.scale(.015,.015)
            c.drawPath(t.path,paint(0xdfdfdf))
            c.restore()
    path=ROOT/'proof'/(name+'.jpg')
    sheet.makeImageSnapshot().save(str(path),sk.EncodedImageFormat.kJPEG,95)
    print(path,flush=True)
    return path

def stills(module,frames,name,width,prelight):
    optics.PRELIGHT=prelight
    p=Camera(width)
    for k in frames:
        guard.budget(ROOT)
        module.scene(p,k)
        p.save(ROOT/'proof'/f'{name}-{k:04}.jpg')

def command(path,width,height,first,n,audio,crf=16.5,preset='veryfast'):
    args=[
        'ffmpeg','-hide_banner','-loglevel','warning','-nostdin','-y',
        '-threads','1','-filter_threads','1','-f','rawvideo','-pix_fmt','bgra',
        '-video_size',f'{width}x{height}','-framerate',str(RATE),'-i','pipe:0'
    ]
    if audio:
        args+=['-threads','1','-ss',f'{first/RATE:.10f}','-t',f'{n/RATE:.10f}','-i',str(audio),
               '-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','256k','-ac','2','-ar',str(AUDIO_RATE)]
    args+=['-vf',PIX,*SDR,'-c:v','libx264','-preset',preset,'-crf',str(crf),
           '-profile:v','high','-level','4.2','-g','120','-bf','3','-threads','2',
           '-bsf:v',VUI,'-video_track_timescale','60000','-movflags','+faststart',str(path)]
    return args

def shutter(f,quality):
    """Measure the exposure as a short fraction of the interval. Always respect cuts."""
    if quality=='dry':return (0.,)
    # Pure vertical travel is integrated continuously on its own moving
    # plane by Camera.travel. Sample camera changes and scale separately.
    fast=[(316,340,.229,5),(372,393,.199,9),(486,503,.159,9),
          (820,854,.114,3),(965,1000,.185,5),(1650,1675,.19,3),
          (1744,2266,.223,5),(2266,2272,.21,5),(2307,2336,.17,7),
          (2370,2401,.158,7)]
    for a,b,span,n in fast:
        if a<=f<b:
            if quality=='master':n+=2
            return tuple(span*(j/(n-1)-.5) for j in range(n))
    return (0.,)

def render(module,name,width,start,end,audio,crf,preset,quality,prelight=False,folder='proof'):
    if not (0<=start<end<=FRAMES):raise ValueError((start,end))
    if width%32:raise ValueError('Use a multiple of 32 for 16:9 4:2:0')
    h=width*9//16
    optics.PRELIGHT=prelight
    assert width<=PLANE[0]
    assert width!=PLANE[0] or not prelight
    if audio:assert audio.exists()
    folder=ROOT/folder
    folder.mkdir(exist_ok=True)
    path=folder/(name+'.mp4')
    temp=folder/(name+'.part.mp4')
    cmd=command(temp,width,h,start,end-start,audio,crf,preset)
    job={'at':stamp(),'name':name,'module':module.__name__,'width':width,'height':h,
         'first':start,'end':end,'rate':RATE,'quality':quality,'preview_media':prelight,'encoder':cmd}
    p=Camera(width)
    c=Camera(width)
    p.motion=quality!='dry'
    c.c.resetMatrix()
    shades={j:sk.Paint(Alphaf=1/j) for j in range(2,26)}
    print('Camera',job,flush=True)
    starttime=time.perf_counter()
    if hasattr(module,'prepare'):module.prepare(start,end)
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE,bufsize=width*h*4)
    try:
        for i in range(start,end):
            if (i-start)%60==0:
                dt=time.perf_counter()-starttime
                print(f'At {i:04d} after {dt:.1f}s, {(i-start)/max(.001,dt):.1f} fps, {guard.budget(ROOT):.1f} GiB free',flush=True)
            samples=shutter(i,quality)
            if hasattr(module,'shutter'):samples=module.shutter(i,samples)
            if len(samples)==1:
                module.scene(p,i)
                raster=p.bgra()
            else:
                for j,off in enumerate(samples):
                    module.scene(p,i+off)
                    if j==0:c.c.drawImage(p.snap(),0,0)
                    else:c.c.drawImage(p.snap(),0,0,LINEAR,shades[j+1])
                raster=c.bgra()
            assert raster.shape==(h,width,4)
            if (i-start)%120==0:
                if int(raster[:,:,3].min())!=255:raise RuntimeError('Film plane must be opaque')
            proc.stdin.write(memoryview(raster))
        proc.stdin.close()
        if proc.wait():raise RuntimeError('FFmpeg returned an error')
    except BaseException:
        if proc.poll() is None:proc.kill()
        proc.wait()
        raise
    temp.replace(path)
    job['end_utc']=stamp()
    job['seconds']=round(time.perf_counter()-starttime,3)
    job['size']=path.stat().st_size
    job['fps']=round((end-start)/job['seconds'],3)
    print('Completed',path,'in',job['seconds'],'s at',job['fps'],'fps',flush=True)
    path.with_suffix('.render.json').write_text(json.dumps(job,indent=2),'utf-8')
    return path

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('module')
    parser.add_argument('name')
    parser.add_argument('--width',type=int,default=960)
    parser.add_argument('--cols',type=int,default=3)
    parser.add_argument('--board')
    parser.add_argument('--stills')
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--end',type=int,default=FRAMES)
    parser.add_argument('--render',action='store_true')
    parser.add_argument('--prelight',action='store_true')
    parser.add_argument('--audio',default='proof/score-first.wav')
    parser.add_argument('--preset',default='veryfast')
    parser.add_argument('--crf',type=float,default=16.5)
    parser.add_argument('--quality',choices=['dry','motion','master'],default='motion')
    parser.add_argument('--folder',default='proof')
    a=parser.parse_args()
    module=importlib.import_module(a.module)
    if a.board:
        board_frames(module,parse(a.board),a.name,min(a.width,448),a.cols,a.prelight)
    if a.stills:
        stills(module,parse(a.stills),a.name,a.width,a.prelight)
    if a.render:
        render(module,a.name,a.width,a.start,a.end,None if a.audio=='none' else ROOT/a.audio,a.crf,a.preset,a.quality,a.prelight,a.folder)
if __name__=='__main__':main()

