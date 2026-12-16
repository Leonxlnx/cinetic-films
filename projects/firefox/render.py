"""Deterministic 60p renderer. Master pieces are lossless YUV420P intermediates."""
from camera import *
import subprocess as sp
import time,hashlib,importlib,argparse
from datetime import datetime,timezone

FPS=60
PLAY=2700
COLOR=['-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-color_range','tv','-chroma_sample_location','left']
FEATURES=['-threads','2','-filter_threads','1']
CONVERT='scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+lanczos,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
FAST=['-movflags','+faststart','-video_track_timescale','60000']
SIGNAL='colorprim=bt709:transfer=bt709:colormatrix=bt709'
PREVIEW=['-c:v','libx264','-preset','veryfast','-crf','16','-profile:v','high','-level','4.2','-pix_fmt','yuv420p','-bf','3','-g','120','-x264-params',SIGNAL+':aq-mode=3:aq-strength=0.8']
LOSSLESS=['-c:v','libx264','-preset','ultrafast','-tune','zerolatency','-qp','0','-g','120','-pix_fmt','yuv420p','-x264-params',SIGNAL]
MP4A=['-c:a','aac','-b:a','256k','-ac','2','-ar','48000']
SCRIPT_SUFFIX='.py'
def now():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')
def sha(path):
    hasher=hashlib.sha256()
    with Path(path).open('rb') as fp:
        for chunk in iter(lambda:fp.read(1<<20),b''):hasher.update(chunk)
    return hasher.hexdigest()
def identity():
    return {s.name:sha(s) for s in ROOT.glob('*'+SCRIPT_SUFFIX)}
def checked(name):
    p=ROOT/name
    if not p.resolve().is_relative_to(ROOT.resolve()):raise ValueError(name)
    return p
def video_pipe(w,h,path,native,audio,start,duration):
    init=['ffmpeg','-nostdin','-loglevel','error','-y']+FEATURES+['-f','rawvideo','-pix_fmt','bgra','-video_size',str(w)+'x'+str(h),'-framerate',str(FPS),'-i','pipe:0']
    music=[]
    if not native and audio:
        p=checked(audio)
        assert p.is_file(),p
        music=['-ss',f'{start/FPS:.9f}','-t',f'{duration/FPS:.9f}','-i',str(p)]
    command=init+music+['-map','0:v:0','-vf',CONVERT,'-fps_mode','passthrough']
    command+=LOSSLESS if native else PREVIEW
    command+=COLOR+['-threads','2']
    if music:command+=['-map','1:a:0']+MP4A
    else:command+=['-an']
    command+=FAST+[str(path)]
    return sp.Popen(command,stdin=sp.PIPE,bufsize=1<<20),command
def temporary(path):
    return path.with_name(path.stem+'.part'+path.suffix)
def ring(start,end):
    return f'{start:04d}-{end:04d}'

# Exposure of the frame (not the sequence duration). Slow detail has a crisp
# shutter, fast motion has a compact angle. Hard edits never share samples.
CUTS={0,88,110,218,298,573,749,755,782,828,868,922,943,975,1262,1292,1400,1429,1588,1627,1722,1830,1883,1927,1937,2023,2114,2181,2367,2406,2616}
GESTURES=[
 (1,9,2,.21),(10,28,5,.24),(29,44,2,.18),(46,58,2,.20),
 (89,91,5,.27),(92,99,11,.28),(100,105,6,.29),(106,109,3,.20),
 (302,313,2,.17),(314,327,4,.20),(328,335,5,.24),(336,352,10,.29),(353,362,3,.21),
 (381,391,11,.31),(392,406,7,.29),(407,421,5,.26),(422,435,2,.20),
 (442,462,4,.21),(463,483,9,.26),(484,493,2,.21),(494,524,5,.24),
 (525,538,3,.22),(574,588,4,.24),(589,604,5,.25),(605,630,7,.27),(631,641,4,.24),
 (642,655,2,.20),(676,699,4,.23),(700,720,2,.22),(760,773,2,.19),(774,804,4,.23),
 (829,848,3,.22),(849,860,2,.21),(1016,1038,3,.17),
 (1039,1050,5,.219),(1051,1076,11,.29),(1077,1094,4,.22),
 (1135,1140,4,.21),(1141,1157,9,.26),(1158,1168,3,.19),
 (1178,1211,2,.18),(1263,1278,2,.17),(1333,1355,2,.16),
 (1356,1379,7,.28),(1380,1397,3,.21),(1435,1456,3,.22),(1457,1480,7,.27),
 (1481,1487,2,.18),(1502,1523,5,.25),(1524,1535,2,.18),(1549,1577,4,.22),
 (1630,1658,5,.227),(1659,1685,2,.173),(1725,1746,2,.19),
 (1768,1790,3,.21),(1791,1798,4,.21),(1799,1815,11,.31),(1816,1825,3,.21),
 (1892,1922,2,.19),(1953,1965,3,.19),(1966,1990,6,.247),(1991,2005,3,.19),(2096,2112,2,.20),
 (2115,2128,4,.22),(2129,2135,3,.23),(2155,2173,4,.23),(2181,2197,3,.19),
 (2205,2214,5,.20),(2215,2237,8,.28),(2238,2255,4,.21),
 (2281,2298,8,.263),(2299,2312,5,.22),(2313,2322,2,.20),
 (2368,2385,7,.27),(2386,2396,3,.22),(2407,2427,6,.22),(2428,2443,4,.19),
 (2476,2487,7,.226),
]
def shutter(f,mode):
    if mode=='master':
        from probe import proposal
        return proposal(f)
    if mode=='off':return 1,0
    count,angle=1,0
    for a,b,n,spin in GESTURES:
        if a<=f<=b:count,angle=n,spin;break
    if mode=='draft':count=2 if count>=8 else 1
    elif mode=='review':count=3 if count>=6 else 2 if count>=3 else 1
    elif mode.isnumeric():count=int(mode);angle=.33
    if f in CUTS or f+1 in CUTS:count=1
    return count,angle
def samples(f,n,angle):
    if n==1:return (float(f),)
    return tuple(f+angle*((i+.5)/n-.5) for i in range(n))
def paint_frame(fn,t,w,h,validate=False):
    s,c=canvas(w,h)
    c.clear(argb('#9C00D8') if validate else argb('#060921'))
    c.scale(w/W,h/H)
    fn(c,t)
    im=s.makeImageSnapshot()
    if im.colorType()!=sk.kBGRA_8888_ColorType:raise ValueError('Require a BGRA platform surface.')
    if validate:
        a=np.asarray(im)
        if np.any(a.view(np.uint32)==argb('#9C00D8')):
            raise ValueError(f'Undrawn pixels at {t}')
    return im
def exposure(fn,f,w,h,mode,validate=False):
    n,angle=shutter(f,mode)
    times=samples(f,n,angle)
    if n==1:return paint_frame(fn,times[0],w,h,validate),1
    # A single sum, then a single final rounding. Avoid iterative 8-bit blends.
    acc=None
    for t in times:
        frame=paint_frame(fn,t,w,h,validate)
        pixels=np.asarray(frame)
        if acc is None:acc=pixels.astype(np.uint16)
        else:cv2.add(acc,pixels,dst=acc,dtype=cv2.CV_16U)
    return cv2.convertScaleAbs(acc,alpha=1/n),n
def export(scene,start,end,output,w=960,mode='draft',audio='',native=False,validate=False):
    guard.budget(ROOT,10)
    path=checked(output)
    assert 0<=start<end<=PLAY
    assert path.suffix=='.mp4'
    assert w%32==0 and 288<=w<=3840
    if native:assert w==W
    h=w*9//16
    path.parent.mkdir(parents=True,exist_ok=True)
    metadata=path.with_suffix('.json')
    revision=identity()
    fn=getattr(importlib.import_module(scene),'act')
    stamp=now()
    partial=temporary(path)
    proc,command=video_pipe(w,h,partial,native,audio,start,end-start)
    print(f'{scene} {ring(start,end)} {w}x{h} {mode}',flush=True)
    tic=time.monotonic();cpu=time.process_time();last=tic
    amount=0
    report=[]
    try:
        for f in range(start,end):
            if (f-start)%24==0:guard.budget(ROOT,10)
            before=time.monotonic()
            im,n=exposure(fn,f,w,h,mode,validate)
            proc.stdin.write(memoryview(im).cast('B'))
            cost=time.monotonic()-before
            amount+=n
            report.append((f,n,round(cost,5)))
            if time.monotonic()-last>30 or f==end-1:
                last=time.monotonic()
                print(f'{f-start+1}/{end-start}  {amount} exposures  {(last-tic):.1f}s  {(f-start+1)/(last-tic):.2f} fps',flush=True)
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('ffmpeg encoding failed')
    except BaseException:
        try:proc.stdin.close()
        finally:proc.wait()
        raise
    seconds=time.monotonic()-tic
    partial.replace(path)
    data={'file':str(path.relative_to(ROOT)),'frame_in':start,'frame_out_exclusive':end,'scene':scene,'width':w,'height':h,'fps':FPS,'frames':end-start,'start':stamp,'end':now(),'wall_seconds':round(seconds,2),'cpu_python':round(time.process_time()-cpu,2),'exposures':amount,'shutter':mode,'native':native,'command':command,'sha256':sha(path),'bytes':path.stat().st_size,'revision':revision,'timings':report}
    metadata.write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(f'{output} {path.stat().st_size/(1024**2):.2f} MiB in {seconds:.1f}s',flush=True)
    return path
def parser():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('scene')
    p.add_argument('start',type=int)
    p.add_argument('end',type=int)
    p.add_argument('output')
    p.add_argument('-w','--width',type=int,default=960)
    p.add_argument('-m','--motion',default='draft')
    p.add_argument('-a','--audio',default='')
    p.add_argument('--native',action='store_true')
    p.add_argument('--validate',action='store_true')
    return p
if __name__=='__main__':
    a=parser().parse_args()
    export(a.scene,a.start,a.end,a.output,a.width,a.motion,a.audio,a.native,a.validate)

