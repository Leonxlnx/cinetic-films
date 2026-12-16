"""From actual exposed samples to a streamable 60 fps H.264 file.
This is the single-process, low-priority offline master path. No frame interpolation."""
from machine import *
import subprocess as sp
import shutil,itertools
from datetime import datetime,timezone

# Negative numbers are not used in the timeline. Only these four joints are cuts.
STOP={0,109,1181,1971,2419}
FENCE={0,109,226,451,509,696,734,867,924,1006,1013,1115,1341,1482,1523,1714,1857,1929,2119,2248,2263,2419,2700}
CUTS=[
# start, samples, integration in 60Hz frames
(0,7,.38),(16,10,.37),(39,7,.36),(49,5,.31),(66,3,.26),(75,1,0),
(93,4,.28),(98,6,.31),(108,2,.29),(109,2,.25),(113,6,.37),(127,4,.31),(148,2,.24),
(155,1,0),(182,3,.29),(187,6,.36),(208,4,.29),(224,3,.29),(237,1,0),
(253,4,.29),(259,8,.34),(274,4,.32),(285,2,.22),(299,1,0),(317,3,.28),
(321,6,.28),(337,2,.19),(346,1,0),(407,3,.24),(420,4,.29),(429,6,.28),
(441,7,.32),(449,6,.34),(464,10,.43),(488,8,.42),(506,4,.37),(515,3,.28),
(535,2,.24),(550,4,.26),(567,6,.32),(598,4,.29),(620,2,.17),(632,4,.28),
(642,6,.29),(666,5,.28),(681,6,.31),(704,7,.32),(717,6,.34),(756,3,.27),
(779,4,.36),(798,6,.34),(823,3,.31),(842,6,.36),(887,4,.33),(912,3,.32),
(931,2,.25),(996,4,.31),(1007,6,.35),(1024,10,.314),(1048,6,.28),(1056,3,.24),
(1078,2,.26),(1109,3,.27),(1116,6,.32),(1141,4,.28),(1165,2,.24),
(1181,4,.23),(1191,5,.26),(1220,6,.26),(1260,8,.26),(1327,4,.27),
(1340,7,.29),(1353,12,.37),(1398,6,.32),(1413,3,.27),(1464,4,.31),
(1481,6,.31),(1513,3,.23),(1536,6,.28),(1561,3,.21),(1573,4,.24),
(1587,6,.30),(1607,3,.25),(1623,2,.25),(1664,4,.27),(1670,6,.28),(1696,4,.29),
(1712,5,.27),(1720,9,.35),(1757,5,.27),(1779,3,.23),(1794,4,.28),(1817,5,.24),
(1833,2,.23),(1855,4,.29),(1877,5,.27),(1897,8,.32),(1917,4,.26),(1924,2,.19),(1943,3,.23),
(1971,3,.23),(1986,4,.27),(2023,6,.28),(2053,3,.23),(2073,2,.22),
(2089,4,.29),(2118,5,.29),(2132,3,.24),(2140,5,.27),(2170,6,.31),(2186,3,.24),
(2207,5,.33),(2227,6,.33),(2243,4,.34),(2252,8,.38),(2267,12,.43),(2307,8,.39),
(2322,5,.31),(2337,6,.33),(2360,3,.28),(2378,1,0),
(2419,7,.32),(2437,4,.30),(2459,2,.27),(2471,1,0),(2500,3,.27),
(2513,5,.29),(2523,7,.32),(2539,4,.29),(2555,3,.27),(2567,2,.23),(2575,1,0)]
def aperture(f,mode):
    lo,n,d=next(t for t in reversed(CUTS) if t[0]<=f)
    if mode=='dry':return ((float(f),1.),)
    if mode=='preview': n=1 if n<=2 else (n+1)//2
    if mode=='fine' and n>=4:n+=n//2
    if n==1:return ((float(f),1.),)
    steps=[(k+.5)/n-.5 for k in range(n)]
    # Slightly feather the exposure at either side. Match the first frame of the
    # new scene at true time, so that a shutter never mixes two different shots.
    w=[1.-.411*(2.*p)**2 for p in steps]
    return tuple((f+d*(max(.0,p) if f in STOP else p),v/sum(w)) for p,v in zip(steps,w))
def expose(e,i,mode):
    exp=aperture(i,mode)
    if len(exp)==1:return e.targets[e.end(float(i))][1].read(components=4,alignment=1,dtype='f1')
    fb=e.target('limbo')[1]
    fb.use()
    fb.clear(.0,.0,.0,.0)
    for f,level in exp:
        img=e.targets[e.end(f)][0]
        e.ctx.enable(gl.BLEND)
        e.ctx.blend_func=gl.ONE,gl.ONE
        try:e.run('expose','limbo',f,{'negative':img},gain=level)
        finally:e.ctx.disable(gl.BLEND)
    t=e.targets['limbo'][0]
    e.run('develop0','onpaper',i,{'print0':t},1,True)
    return e.targets['onpaper'][1].read(components=4,alignment=1,dtype='f1')
def status():
    return datetime.now(timezone.utc).isoformat(timespec='seconds')
def hashfile(path):
    with open(path,'rb') as r:return hashlib.file_digest(r,'sha256').hexdigest()
def evidence(mode,w=1920,ratio=1.):
    return {'size':[w,w*9//16],'time':status(),'samples':sum(len(aperture(f,mode)) for f in range(2576)),
            'mode':mode,'weights':CUTS,'scale':ratio,
            'code':{f.name:hashfile(f) for ext in ('*.glsl','*.vert','machine.py','export.py') for f in sorted(P.glob(ext))},
            'music':hashfile(Q/'proof.m4a')}
def scenes(w,h,mode,frames,log):
    ctx=gl.create_standalone_context(require=330)
    guard.budget(P,10)
    # Framebuffer creation restores the previous binding, so keep a tiny valid FBO alive across swaps.
    parking=ctx.simple_framebuffer((1,1))
    parking.use()
    print(ctx.info['GL_RENDERER'],w,h,status(),flush=True)
    when=time.perf_counter()
    last=None
    limit=time.monotonic()+3.
    for begin,items in itertools.groupby(frames,lambda i:max(v for v in FENCE if v<=i)):
        stamp=time.perf_counter()
        count=0;total=0
        with Engine(w,h,ctx=ctx) as e:
            for i in items:
                if i<=2575 or last is None:
                    last=expose(e,i,mode)
                    total+=len(aperture(i,mode))
                yield i,last
                count+=1
                if time.monotonic()>=limit:
                    guard.budget(P,10)
                    limit=time.monotonic()+3.
                    print('frame',i,'time',round(time.perf_counter()-when,1),flush=True)
            ctx.finish()
            defects=ctx.error
            if defects!='GL_NO_ERROR':raise RuntimeError('frame %s, %s'%(i,defects))
            mem=guard.report(P)
            gb=round(sum(t.width*t.height*t.components*({'f4':4,'f2':2}.get(t.dtype,1)) for t in [*e.source.values(),*(a[0] for a in e.targets.values())])/1048576,2)
            elapsed=round(time.perf_counter()-stamp,3)
            log.append(dict(first=begin,last=i,frames=count,samples=total,elapsed=elapsed,estimate_mib=gb,memory=mem))
            print('reel %4d–%4d | %5d exposures | %7.2fs | %6.2f MiB textures |'%(begin,i,total,elapsed,gb),mem,flush=True)
            parking.use()
        guard.budget(P,10)
    parking.release()
    ctx.release()
def render(mode='preview',stem='preview',crf=None,ss=None):
    assert mode in ('preview','dry','full','fine') and re.fullmatch(r'[-\w]+',stem)
    small=mode=='preview'
    outw=960 if small else 1920
    outh=outw*9//16
    if ss is None:ss=1.
    ss=float(ss)
    w=round(outw*ss/32)*32
    h=w*9//16
    output=Q/(stem+'.mp4')
    temp=Q/(stem+'-exposing.mp4')
    if crf is None:crf=16 if small else 15
    meta=evidence(mode,w,ss)
    print(mode,stem,meta['samples'],'exposures',flush=True)
    title='Grok Bot'
    note=(Q/'public.txt').read_text('utf8').strip()
    fmt='scale=%d:%d:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'%(outw,outh)
    args=['ffmpeg','-nostdin','-hide_banner','-y','-loglevel','error','-threads','1','-filter_threads','1',
          '-f','rawvideo','-s',f'{w}x{h}','-pix_fmt','rgba','-framerate','60','-i','pipe:0','-i',str(Q/'proof.m4a'),
          '-map','0:v:0','-map','1:a:0','-vf',fmt,'-c:v','libx264','-preset','veryfast' if small else 'fast',
          '-crf',str(crf),'-maxrate','11M' if small else '24500k','-bufsize','12M' if small else '31500k',
          '-threads','3','-g','60','-keyint_min','1','-sc_threshold','30','-profile:v','high','-level:v','4.2',
          '-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709',
          '-c:a','copy','-map_metadata','-1','-map_chapters','-1','-metadata','title='+title,'-metadata','comment='+note,
          '-movflags','+faststart',str(temp)]
    log=meta['reels']=[]
    start=time.perf_counter()
    with sp.Popen(args,stdin=sp.PIPE) as encoder:
        try:
            for i,pix in scenes(w,h,mode,range(2700),log):
                assert encoder.stdin.write(pix)==w*h*4
            encoder.stdin.close()
        finally:
            if not encoder.stdin.closed:encoder.stdin.close()
        assert encoder.wait()==0
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_format','-show_streams','-of','json',temp]))
    v,a=data['streams']
    assert v['width']==outw and v['height']==outh and v['nb_frames']=='2700'
    assert all(t['start_time']=='0.000000' and abs(float(t['duration'])-45.)<1e-6 for t in (a,v,data['format']))
    assert v['avg_frame_rate']==v['r_frame_rate']=='60/1'
    assert (a['sample_rate'],a['channels'])==('48000',2)
    assert a['codec_name']=='aac' and v['codec_name']=='h264'
    assert all(v.get(k)=='bt709' for k in ('color_space','color_transfer','color_primaries'))
    assert data['format']['tags']['comment']==note
    meta.update(seconds=time.perf_counter()-start,sha256=hashfile(temp),bytes=temp.stat().st_size,format=data)
    hist=D/('proof-'+stem+'-'+meta['sha256'][:12]+'.json')
    hist.write_text(json.dumps(meta,indent=2,ensure_ascii=False),'utf8')
    if output.exists():
        prior=D/(stem+'-'+hashfile(output)[:12]+'.mp4')
        if not prior.exists():shutil.copy2(output,prior)
    os.replace(temp,output)
    print(output.name,meta['bytes'],meta['sha256'],'took',meta['seconds'],status(),flush=True)
def poses(name,mode='full',frames='0,23,70,126,204,296,386,452,470,510,612,698,734,861,910,1032,1145,1257,1378,1485,1507,1620,1706,1742,1891,2017,2114,2210,2271,2326,2454,2541,2575',wide='1920'):
    w=int(wide);h=w*9//16
    frames=[int(k) for k in frames.split(',')]
    out=D/name
    out.mkdir(exist_ok=True)
    log=[]
    for i,c in scenes(w,h,mode,frames,log):
        plate=Image.frombytes('RGBA',(w,h),c).convert('RGB')
        plate.save(out/f'{i:04d}.png',compress_level=2)
    (out/'shot.json').write_text(json.dumps(log,indent=2),'utf8')
    print(status(),name,'individual sample checks',len(frames),sum(a['elapsed'] for a in log))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='poses':poses(*sys.argv[2:])
    else:render(*sys.argv[1:])
