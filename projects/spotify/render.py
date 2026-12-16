"""Deterministic CPU renderer. Designed to run inside the workspace serial gate."""
from common import *
import subprocess as sp
import argparse, time
from dataclasses import dataclass
import splice
from contextlib import contextmanager
TIMESPAN=2700
FPS=60
class Budget:
    def __init__(self,width=1920,quality='proof',version=0):
        self.w=width; self.h=round(width*9/16)
        assert self.w%2==self.h%2==0 and self.w*9==self.h*16
        self.q=quality;self.version=version;self.painted=0
    def times(self,f,fast,cuts):
        n=fast if self.q=='native' else 1 if self.q=='rush' else max(1,math.ceil(fast/2.5))
        if f in cuts:n=1
        if n==1:return (float(f),)
        shutter=.46
        if self.q=='native':
            from picture import exposure
            n,shutter=exposure(f,n)
        return tuple(f+shutter*((i+.5)/n-.5) for i in range(n))
def splice_samples(f):
    if 1495<=f<=1538:return 5
    if 1617<=f<1681:return 2
    if 1692<=f<=1768:return 4
    if 1863<=f<=1908:return 5
    return 1
def choose(scene):
    if scene=='splice':
        return splice.scene,splice_samples,{1434,1575,1631,1772,1856,1913,2025}
    from picture import scene as s,samples,cuts
    return s,samples,cuts
def getscene(scene,b,f):
    """Return premultiplied native BGRA for the direct FFmpeg pipe."""
    painter,samples,cuts=choose(scene)
    samples_at=b.times(f,samples(f),cuts)
    accumulator=None
    for t in samples_at:
        c,arr=new_canvas(b.w,b.h,native=True)
        c.scale(b.w/1920,b.w/1920)
        painter(c,t,version=b.version,raster=max(704,b.w))
        b.painted+=1
        if len(samples_at)==1:return arr
        if accumulator is None:
            accumulator=arr.astype(np.uint16)
        else:cv.add(accumulator,arr,dst=accumulator,dtype=cv.CV_16U)
    return cv.convertScaleAbs(accumulator,alpha=1/len(samples_at))

def encode_flags(b,crf=None,preset=None):
    if crf is None:crf=15.0 if b.q=='native' else 17 if b.q=='proof' else 19
    if preset is None:preset='medium' if b.q=='native' else 'veryfast'
    return ['-vf','scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,setsar=1',
            '-c:v','libx264','-preset',preset,'-crf',str(crf),'-threads','2','-pix_fmt','yuv420p',
            '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv',
            '-x264-params','keyint=120:min-keyint=15:scenecut=40:colorprim=bt709:transfer=bt709:colormatrix=bt709:range=tv']
def command(out,b,start,end,track,crf=None,preset=None):
    cmd=['ffmpeg','-hide_banner','-v','error','-y','-threads','1','-filter_threads','1',
         '-f','rawvideo','-pix_fmt','bgra','-s',f'{b.w}x{b.h}','-r',str(FPS),'-i','pipe:0']
    if track:
        cmd+=['-ss',f'{start/60:.9f}','-t',f'{(end-start)/60:.9f}','-i',str(track),
              '-map','0:v:0','-map','1:a:0','-c:a','aac','-b:a','288k','-ar','48000','-ac','2']
    else:cmd+=['-an']
    cmd+=encode_flags(b,crf,preset)+['-movflags','+faststart',str(out)]
    return cmd

def count(path):
    j=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=nb_frames,codec_type,width,height,duration,r_frame_rate,sample_rate,channels,pix_fmt,color_range,color_space,color_transfer,color_primaries','-of','json',str(path)]))
    return j['streams']
def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def render(scene,out,b,start,end,track=None,crf=None,preset=None,observer=None,metadata=None):
    out=Path(out)
    out.parent.mkdir(parents=True,exist_ok=True)
    if not 0<=start<end<=TIMESPAN:raise ValueError((start,end))
    if track and not Path(track).exists():raise FileNotFoundError(track)
    guard.budget(H,10)
    tmp=out.with_name(out.stem+'.part.mp4')
    cmd=command(tmp,b,start,end,track,crf,preset)
    if metadata:
        for key,value in metadata.items():cmd[-1:-1]=['-metadata',key+'='+value]
    flags=sp.CREATE_NO_WINDOW if os.name=='nt' else 0
    print(f'{scene} {start:d}..{end-1:d} v{b.version} {b.w} x {b.h} {b.q}',flush=True)
    t0=time.perf_counter();lap=t0;painted_before=b.painted
    p=sp.Popen(cmd,stdin=sp.PIPE,creationflags=flags)
    try:
        for i in range(start,end):
            if (i-start)%180==0:guard.budget(H,9)
            arr=getscene(scene,b,i)
            p.stdin.write(memoryview(arr).cast('B'))
            if observer is not None:observer(i,arr)
            if (i-start+1)%90==0 or i==end-1:
                t=time.perf_counter()
                print(f'  f{i:04}   {t-lap:.1f} s chunk   {(i-start+1)/(t-t0):.2f} fps   {t-t0:.1f} s total',flush=True)
                lap=t
    finally:
        try:p.stdin.close()
        finally:code=p.wait()
    if code:raise RuntimeError('FFmpeg failed')
    streams=count(tmp)
    if int(streams[0]['nb_frames'])!=end-start:raise RuntimeError('wrong frame count',streams)
    if track and (len(streams)<2 or abs(float(streams[1]['duration'])-(end-start)/60)>.001):raise RuntimeError('wrong sound duration',streams)
    tmp.replace(out)
    duration=round(time.perf_counter()-t0,1)
    result=dict(path=str(out.relative_to(H)),scene=scene,start=start,end=end,profile=b.q,version=b.version,temporal_samples=b.painted-painted_before,
                elapsed=duration,bytes=out.stat().st_size,sha256=digest(out),streams=streams)
    out.with_suffix('.receipt.json').write_text(json.dumps(result,indent=2))
    print(json.dumps(result,separators=(',',':')),flush=True)
    return out
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('out')
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--quality',choices=['native','proof','rush'],default='native')
    parser.add_argument('--version',type=int,default=0)
    parser.add_argument('--start',type=int,default=0)
    parser.add_argument('--end',type=int,default=2700)
    parser.add_argument('--scene',choices=['splice','film'],default='film')
    parser.add_argument('--track',default='review/mix.wav')
    parser.add_argument('--mute',action='store_true')
    parser.add_argument('--crf',type=float)
    parser.add_argument('--preset')
    o=parser.parse_args()
    b=Budget(o.width,o.quality,o.version)
    render(o.scene,H/o.out,b,o.start,o.end,None if o.mute else H/o.track,o.crf,o.preset)
if __name__=='__main__':main()
