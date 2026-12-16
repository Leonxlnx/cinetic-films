"""Render a contiguous run of the Aperture edit.

    render.py <reel> <first> <end-exclusive> [-w 1920] [-q 1.0] [--crf 16.4]

All camera, editor and control coordinates resolve on this raster. No
intermediate lower-resolution frames, AI interpolation or frame skipping.
Each independent movie retains 60,000 video ticks per second for lossless
joins. The mezzanine is already the final H.264 picture stream.
"""
from pathlib import Path
import math,sys,os,time,json,argparse,importlib,subprocess,re,hashlib
import datetime as dt
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import direction as D
from PIL import Image

def utc():return dt.datetime.now(dt.timezone.utc).isoformat(timespec='seconds')
def signature(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def info(path):
    m=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries',
          'stream=codec_name,pix_fmt,field_order,profile,width,height,avg_frame_rate,r_frame_rate,nb_frames,duration,time_base,color_range,color_primaries,color_transfer,color_space,sample_aspect_ratio,bit_rate',
          '-of','json',str(path)])
    return json.loads(m)['streams'][0]
def active_sources():
    paths=[P/'render.py',P/'source'/'markings.png',P/'source'/'native-motion.json',
           P/'source'/'native-camera.json',P/'source'/'bevel-evaluated.npz']
    paths.extend(sorted((P/'source').glob('*.ttf')))
    for pat in ['*.py','*.glsl','*.vert','*.frag']:
        paths.extend(sorted((P/'studio').glob(pat)))
    return {str(p.relative_to(P)):signature(p) for p in paths if p.is_file()}
def entry(name):
    if not re.fullmatch('[a-zA-Z0-9._-]+',name) or name in {'.','..'}:raise ValueError(name)
    return name

def render(name,start,end,width=1920,quality=1.,crf=16.4,preset='medium',replace=False,
           save=(),force_samples=0,keyint=120,force_cuts=False):
    if 0 not in D.REGISTRY:D.load()
    height=width*9//16
    if width>1920 or width%32 or not 0<=start<end<=2700:raise ValueError((width,start,end))
    if quality<=0 or quality>2:raise ValueError('quality')
    target=P/'frames'/entry(name)
    target.mkdir(exist_ok=True,parents=True)
    label=f'{start:04d}-{end:04d}'
    dest=target/(label+'.mp4')
    temp=target/(label+'.part.mp4')
    meta=target/(label+'.json')
    if dest.exists() and not replace:raise FileExistsError(dest)
    out=P/'proofs'/entry(name)
    out.mkdir(exist_ok=True,parents=True)
    guard.budget(P,10)
    conv=('scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:'
          'flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,'
          'format=yuv420p,setsar=1,setfield=prog,'
          'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
    cuts=[x for x in sorted(D.REGISTRY) if start<x<end]
    log=dict(started=utc(),reel=name,start=start,end=end,width=width,height=height,
             quality=quality,crf=crf,preset=preset,force_samples=force_samples,cuts=cuts,
             sources=active_sources(),samples={},times={})
    args=['ffmpeg','-hide_banner','-v','error','-nostdin','-y','-threads','2','-f','rawvideo',
          '-framerate','60','-pixel_format','rgba','-video_size',f'{width}x{height}','-i','pipe:0',
          '-filter_threads','2','-vf',conv,'-an','-vcodec','libx264','-preset',preset,'-crf',str(crf),
          '-threads','3','-g',str(keyint),'-bf','3','-profile:v','high','-level:v','4.2',
          '-colorspace','bt709','-color_range','tv','-color_trc','bt709','-color_primaries','bt709',
          '-x264-params','colorprim=bt709:transfer=bt709:colormatrix=bt709',
          '-video_track_timescale','60000','-pix_fmt','yuv420p','-fps_mode','passthrough',
          '-map_metadata','-1','-movflags','+faststart']
    if cuts and force_cuts:args+=['-force_key_frames',','.join(str((v-start)/60) for v in cuts)]
    args.append(str(temp))
    log['ffmpeg']=args[:-1]
    t0=time.perf_counter()
    print('Frames',start,end,'at',width,height,'Q',quality,flush=True)
    with D.Director(width) as lens:
        with subprocess.Popen(args,stdin=subprocess.PIPE,bufsize=2**20) as pipe:
            try:
                for f in range(start,end):
                    t=time.perf_counter()
                    if (f-start)%30==0:
                        guard.budget(P,10)
                        if (f-start)%60==0:
                            elapsed=t-t0
                            print(f'{f}  {elapsed:.1f}s rendered',guard.report(P),flush=True)
                    frame=lens.shoot(f,quality,force_n=force_samples)
                    if f in save:
                        Image.fromarray(frame).convert('RGB').save(out/f'{f:04d}.png',compress_level=2)
                    if (f-start)%30==0 or f in save or f in cuts:
                        log['samples'][str(f)]=dict(
                            scene=D.find(f).action,
                            digest=hashlib.sha256(frame).hexdigest(),
                            rgb=[int(v) for v in frame[height//2,width//2,:3]])
                    if frame.shape!=(height,width,4):raise ValueError(frame.shape)
                    pipe.stdin.write(frame)
                    log['times'][str(f)]=round(time.perf_counter()-t,4)
            finally:pipe.stdin.close()
            if pipe.wait()!=0:raise RuntimeError('Picture did not encode')
        log['gpu']=lens.eye.ctx.info['GL_RENDERER']
    receipt=info(temp)
    if int(receipt['nb_frames'])!=end-start or receipt['avg_frame_rate']!='60/1':
        raise RuntimeError(receipt)
    if abs(float(receipt['duration'])-(end-start)/60)>.0001:raise RuntimeError(receipt)
    if receipt['height']!=height or receipt['width']!=width:raise RuntimeError(receipt)
    if receipt['color_range']!='tv' or any(receipt.get(k)!='bt709' for k in ('color_space','color_transfer','color_primaries')):
        raise RuntimeError(receipt)
    os.replace(temp,dest)
    log.update(ended=utc(),seconds=round(time.perf_counter()-t0,3),
               stream=receipt,size=dest.stat().st_size,sha256=signature(dest))
    meta.write_text(json.dumps(log,indent=2))
    print(dest,receipt['nb_frames'],'frames',round(log['size']/2**20,3),
          'MiB in',log['seconds'],'s',log['sha256'][:14],flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('name')
    p.add_argument('start',type=int)
    p.add_argument('end',type=int)
    p.add_argument('-w','--width',type=int,default=1920)
    p.add_argument('-q','--quality',type=float,default=1.)
    p.add_argument('--crf',type=float,default=16.4)
    p.add_argument('--preset',default='medium')
    p.add_argument('--replace',action='store_true')
    p.add_argument('--save',nargs='*',type=int,default=[])
    p.add_argument('--force-samples',type=int,default=0)
    p.add_argument('--keyint',type=int,default=120)
    p.add_argument('--force-cuts',action='store_true')
    render(**vars(p.parse_args()))
