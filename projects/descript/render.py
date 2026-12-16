"""CPU-only power-bounded picture pipeline for The Count-In.

Executions are owned by projects/queue_run.py. Chapters are recovery points
only. Every pixel, sample and film action is based on the global timeline.
"""
from common import *
import re,subprocess as sp,gc,time,zlib
from fractions import Fraction
from dataclasses import dataclass
import soundfile as sf
import cut

TITLE='Descript | The Count-In'
TIMESCALE=60000
UNIT=TIMESCALE//FPS
FF=['ffmpeg','-hide_banner','-nostdin','-v','error','-xerror','-y',
    '-filter_threads','1','-filter_complex_threads','1']
MIX=BUILD/'mix.wav'
SOURCES=['cut.py','film.py','words.py','press.py','common.py','lamps.py',
         'signal_type.py','intro.py','demo.py','script_ui.py','splice.py',
         'cards.py','audition.py','ending.py','fold.py','roller.py','exchange.py','build/take.wav',
         'fonts/dmsans.ttf','fonts/instrumentsans.ttf']
FORCE=(0,190,438,480,520,544,558,580,720,848,1046,1181,1246,1305,
       1386,1466,1589,1702,1842,1913,1933,1947,1974,2057,2079,2093,
       2124,2211,2371,2521,2584)
CONVERT=('scale=iw:ih:in_range=full:out_range=limited:out_color_matrix=bt709:'
         'out_chroma_loc=left:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,'
         'format=yuv420p,setsar=1,'
         'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
DRAW_ARGS=['-pix_fmt','yuv420p','-color_primaries','bt709','-color_trc','bt709',
           '-colorspace','bt709','-color_range','tv','-chroma_sample_location','left',
           '-field_order','progressive']
@dataclass(frozen=True)
class Job:
    name:str
    width:int
    quality:float
    points:tuple
    output:Path
    @property
    def a(self):return self.points[0]
    @property
    def b(self):return self.points[-1]
    @property
    def n(self):return self.b-self.a
    @property
    def height(self):return 9*self.width//16
    @property
    def entries(self):return tuple(zip(self.points,self.points[1:]))
    @property
    def cache(self):return BUILD/('video-'+self.name)

JOBS={
  'test':Job('test',1280,15.5,(1140,1560),PROOF/'paste.mp4'),
  'preview':Job('preview',960,16.,(0,1083,1842,2265,cut.END_LOCK,LENGTH),ROOT/'preview.mp4'),
  'native':Job('native',1920,12.5,(0,378,777,1083,1491,1842,2112,2265,cut.END_LOCK,LENGTH),
               ROOT/'final.mp4')}

def creative_minutes():
    log=(ROOT/'WORK.md').read_text(encoding='utf-8-sig').split('## Production')[0]
    return sum(map(int,re.findall(r'\| (\d+) \|$',log,re.M)))

def preflight():
    minutes=creative_minutes()
    if minutes<180:raise RuntimeError('The required design work is still in progress.')
    guard.budget(ROOT,10)
    if os.name=='nt':
        # Support both the bounded job object and the documented priority fallback.
        import psutil
        from queue_run import snapshot
        assert ('descript','running') in [tuple(s[:2]) for s in snapshot()]
    m=sf.info(MIX)
    assert m.frames==LENGTH*SPF and m.samplerate==SR and m.channels==2
    assert (ROOT/'public.txt').read_text(encoding='utf-8').find('Ketsa.uk')>=0
    return minutes

def probe(path,count=False):
    opts=['-count_frames'] if count else []
    cmd=['ffprobe','-v','error','-threads','1',*opts,
         '-show_format','-show_streams','-show_data_hash','SHA256','-of','json',str(path)]
    return json.loads(sp.check_output(cmd))
def verify_video(info,job,n):
    v=next(s for s in info['streams'] if s['codec_type']=='video')
    expect=dict(width=job.width,height=job.height,codec_name='h264',profile='High',
                pix_fmt='yuv420p',field_order='progressive',sample_aspect_ratio='1:1',
                color_space='bt709',color_range='tv',color_transfer='bt709',
                color_primaries='bt709',chroma_location='left',has_b_frames=0)
    for k,target in expect.items():assert v.get(k)==target,(k,v.get(k),target)
    assert Fraction(v['r_frame_rate'])==FPS and Fraction(v['avg_frame_rate'])==FPS
    assert int(v['start_pts'])==0 and Fraction(v['time_base'])==Fraction(1,TIMESCALE)
    assert int(v['nb_frames'])==n and int(v['duration_ts'])==n*UNIT,(v['nb_frames'],v['duration_ts'],n)
    assert v.get('extradata_hash','').startswith('SHA256:')
    return v
def verify_mux(path,job):
    info=probe(path)
    assert len(info['streams'])==2
    v=verify_video(info,job,job.n)
    a=next(s for s in info['streams'] if s['codec_type']=='audio')
    assert a['codec_name']=='aac' and a['profile']=='LC'
    assert int(a['sample_rate'])==SR and a['channels']==2 and a['channel_layout']=='stereo'
    assert int(a['start_pts'])==0 and Fraction(a['time_base'])==Fraction(1,SR)
    assert int(a['duration_ts'])==job.n*SPF,(a['duration_ts'],job.n*SPF)
    fmt=info['format']
    assert float(fmt['start_time'])==0
    assert abs(float(fmt['duration'])-job.n/FPS)<.00001
    tags=fmt.get('tags',{})
    assert tags.get('title','')==TITLE
    assert tags.get('comment','').strip()==(ROOT/'public.txt').read_text(encoding='utf-8').strip()
    return info

def hashes():
    source={i:digest(ROOT/i) for i in SOURCES}
    source['lettering.py']=digest(REPO/'cinetic-studio/scripts/lettering.py')
    source['ffmpeg']=sp.check_output(['ffmpeg','-version'],encoding='utf-8').splitlines()[0]
    return source

def chapter(job,a,b,path):
    # No presentation reordering. Every integer duration is exactly
    # one thousand ticks, including both sides of each recovery point.
    preset='medium' if job.name=='native' else 'veryfast'
    params=('threads=2:lookahead-threads=1:sync-lookahead=1:rc-lookahead=20:'
            'ref=3:bframes=0:weightp=0:open-gop=0:aud=1:repeat-headers=1:'
            'scenecut=0:keyint=120:min-keyint=1:aq-mode=2:aq-strength=0.87:'
            'colorprim=bt709:transfer=bt709:colormatrix=bt709:fullrange=off:chromaloc=0')
    if a==cut.END_LOCK:
        # Keep the one perfect, motionless IDR as the exact reference.
        # Avoid coding changing residual noise on the already static title.
        params+=f':zones=0,0,q=9/1,{b-a-1},q=35'
    timestamps=[f'{(f-a)/FPS:.8f}' for f in FORCE if a<f<b]
    forced=['-force_key_frames',','.join(timestamps),'-forced-idr','1'] if timestamps else []
    return FF+[
         '-f','rawvideo','-pixel_format','bgra','-video_size',f'{job.width}x{job.height}',
         '-framerate',str(FPS),'-threads','1','-i','pipe:0','-an','-sn','-dn',
         '-vf',CONVERT,'-fps_mode','passthrough',
         '-map_metadata','-1','-c:v','libx264','-preset',preset,'-profile:v','high',
         '-level:v','4.2','-crf',str(job.quality),'-threads:v','2',
         '-x264-params',params,*forced,*DRAW_ARGS,'-video_track_timescale',str(TIMESCALE),
         '-movflags','+write_colr',str(path)]

def draw_part(job,a,b,working):
    import film,lamps
    guard.budget(ROOT,10)
    started=time.perf_counter()
    command=chapter(job,a,b,working)
    proc=sp.Popen(command,stdin=sp.PIPE,bufsize=2**20)
    first_hash=None
    lock=None
    frames=[]
    now=started
    try:
        for i in range(a,b):
            if (i-a)%40==0:
                guard.budget(ROOT,10)
            # Every moving position is evaluated separately. For the one
            # static end hold check both independent endpoint renders.
            if i>=cut.END_LOCK and lock is not None and i!=b-1:
                bgra=lock
                crc=first_hash
            else:
                bgra=film.picture(i,job.width)
                assert bgra.shape==(job.height,job.width,4)
                assert bgra.flags.c_contiguous and bgra.dtype==np.uint8
                if np.min(bgra[:,:,3])!=255:
                    raise RuntimeError(f'Unexpected transparent edge at {i}')
                crc='%08x'%zlib.crc32(bgra)
                if i==cut.END_LOCK:
                    first_hash=crc
                    lock=bgra
                elif i>cut.END_LOCK:
                    assert crc==first_hash and np.array_equal(bgra,lock)
            frames.append(crc)
            view=memoryview(bgra).cast('B')
            assert proc.stdin.write(view)==view.nbytes
            if time.perf_counter()-now>26:
                now=time.perf_counter()
                print(f'{job.name} f{i}, {(i+1-a)/(now-started):.2f} fps, {guard.report(ROOT)}',flush=True)
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError('Encoder exited unsuccessfully.')
    except BaseException:
        if proc.poll() is None:
            proc.kill()
            proc.wait()
        raise
    seconds=time.perf_counter()-started
    v=verify_video(probe(working),job,b-a)
    info=dict(a=a,b=b,source_crc32=frames,sha256=digest(working),bytes=working.stat().st_size,
              avcc=v['extradata_hash'],encode_seconds=round(seconds,3),
              fps=round((b-a)/seconds,3))
    print(job.name,(a,b),round(seconds,1),'sec',round(info['bytes']/1048576,2),'MiB',
          info['avcc'][:21],guard.report(ROOT),flush=True)
    lamps.sample.cache_clear()
    gc.collect()
    return info

def chapter_inputs(a,b,source):
    """Keep earlier encoded chapters when the isolated cut is unreachable.

    The unchanged path must reduce byte-for-byte to the previous source
    after removing this one guarded branch. Any other change to the gate
    or surrounding code invalidates that cache entry.
    """
    if a<1001 and 918<b:return source
    path=(ROOT/'demo.py').read_bytes()
    gate=(b'    if 918<=f<1001:\n'
          b'        import exchange\n'
          b'        return exchange.paint_turn(c,f,curved)\n')
    if path.count(gate)!=1:return source
    minimal=source.copy()
    minimal.pop('exchange.py')
    minimal['demo.py']=hashlib.sha256(path.replace(gate,b'')).hexdigest()
    return minimal

def obtain(job,a,b,source,force=False):
    path=job.cache/f'f{a:04d}-{b:04d}.mp4'
    check=path.with_suffix('.json')
    working=path.with_suffix('.partial.mp4')
    config=dict(encoder=chapter(job,a,b,working.name),source=chapter_inputs(a,b,source))
    if not force and path.is_file() and check.is_file():
        row=json.loads(check.read_text(encoding='utf-8'))
        if row.get('config')==config and digest(path)==row.get('sha256'):
            print('Recovering',path.name,row['avcc'][:21],flush=True)
            return path,row
    row=draw_part(job,a,b,working)
    row['config']=config
    if hashes()!=source:raise RuntimeError('Artwork changed while exporting.')
    working.replace(path)
    dump(check,row)
    return path,row

def mux(job,chapters):
    avcc={r['avcc'] for p,r in chapters}
    if len(avcc)!=1:raise RuntimeError('Codec parameter sets differ between chapters.')
    head=job.cache/'pieces.ffconcat'
    lines=['ffconcat version 1.0']
    for path,row in chapters:
        lines.extend([f"file '{path.name}'",f"duration {(row['b']-row['a'])/FPS:.9f}"])
    head.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    comment=(ROOT/'public.txt').read_text(encoding='utf-8').strip()
    table=f'setts=pts=N*{UNIT}:dts=N*{UNIT}:duration={UNIT}:time_base=1/{TIMESCALE}'
    working=job.output.with_suffix('.partial.mp4')
    cmd=FF+['-threads','1','-f','concat','-safe','1','-auto_convert','1','-i',str(head),
        '-threads','1','-i',str(MIX),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
        '-map_chapters','-1','-c:v','copy','-copytb','1','-bsf:v',table,
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
        '-af',f'atrim=start_sample={job.a*SPF}:end_sample={job.b*SPF},asetpts=PTS-STARTPTS',
        '-c:a','aac','-b:a','256k','-ac','2','-ar',str(SR),'-threads:a','1',
        '-video_track_timescale',str(TIMESCALE),'-movflags','+faststart+write_colr',
        '-metadata','title='+TITLE,'-metadata','comment='+comment,str(working)]
    sp.run(cmd,check=True)
    info=verify_mux(working,job)
    working.replace(job.output)
    return info

def run(name,force=False):
    minutes=preflight()
    job=JOBS[name]
    job.cache.mkdir(exist_ok=True)
    start=stamp()
    source=hashes()
    audio=digest(MIX)
    print(start,job.name,f'active design {minutes} min',guard.report(ROOT),flush=True)
    parts=[obtain(job,a,b,source,force) for a,b in job.entries]
    assert hashes()==source and digest(MIX)==audio
    info=mux(job,parts)
    filename=job.output.name
    size=job.output.stat().st_size
    sha=digest(job.output)
    assert size<85*1024**2,(size,'bytes')
    record=dict(file=filename,started=start,finished=stamp(),design_minutes=minutes,
                points=job.points,bytes=size,sha256=sha,source=source,mix=audio,
                chapters=[{k:v for k,v in row.items() if k!='config'} for p,row in parts])
    dump(PROOF/(job.name+'-production.json'),record)
    print(filename,size,sha,flush=True)
    from verify import verify
    verify(job,record)

if __name__=='__main__':
    import argparse
    parser=argparse.ArgumentParser()
    parser.add_argument('job',choices=[*JOBS,'reviews'])
    parser.add_argument('--fresh',action='store_true')
    args=parser.parse_args()
    stages=('test','preview') if args.job=='reviews' else (args.job,)
    for stage_name in stages:
        run(stage_name,args.fresh)
        gc.collect()
