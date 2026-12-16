"""Recoverable frame renderer and final mux. Invoke through queue_run.py.

The 60 Hz master uses every simulation time. The first screening pass
uses every second position at 30 Hz with identical duration. The only raw
frames are transient BGRA buffers on the pipe to libx264. The stereo master
is encoded once from its own 48 kHz timeline after picture is assembled.
"""
from pathlib import Path
from dataclasses import dataclass,asdict
from fractions import Fraction
import argparse,sys,os,time,subprocess,hashlib,math,json,re
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
from exposure import Camera,capture,tally
from motion import LENGTH,STILL,FPS
import cv2 as cv
cv.setNumThreads(1)
import numpy as np

BUILD=P/'render'
REVIEW=P/'review'
AUDIO=BUILD/'master.wav'
TITLE='v0 · Can a website bloom?'
SECTIONS=(0,596,1192,1884,2353,LENGTH)
BEATS=(0,128,245,376,431,596,713,1009,1192,1316,1416,1650,1796,1884,2001,2118,2353,2470,2587)
MOTION_SOURCE=(
    'boards.py','botanical_icons.py','code_ink.py','construction.py','controls.py',
    'experience.py','exposure.py','garden.py','ink_join.py','leading.py','interface.py','motion.py','opening.py',
    'pack.py','site.js','site_art.py','stage.py','studio.py','transport.py','vector.py',
    'water.py','render.py','assets/v0.svg','assets/g400.ttf','assets/g450.ttf',
    'assets/g500.ttf','assets/g550.ttf'
)

@dataclass(frozen=True)
class Recipe:
    width:int
    quality:int
    level:str
    variant:str
    crf:float
    preset:str
    rate:int=60
    @property
    def step(self):return FPS//self.rate
    @property
    def height(self):return self.width*9//16

PROFILES={
    'passage':Recipe(1440,2,'sequence','A',15.8,'veryfast'),
    'preview':Recipe(960,1,'screening','A',16.2,'veryfast',30),
    'master':Recipe(1920,3,'native','A',15.,'fast')
}

def digest(source):
    h=hashlib.sha256()
    with Path(source).open('rb') as f:
        for chunk in iter(lambda:f.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()

def packet(cmd):
    job=subprocess.run(cmd,capture_output=True,check=True)
    return json.loads(job.stdout.decode('utf8'))

def inspect(movie):
    keys='codec_name,profile,level,codec_type,width,height,pix_fmt,color_range,color_space,color_transfer,color_primaries,sample_aspect_ratio,field_order,avg_frame_rate,r_frame_rate,nb_frames,duration,sample_rate,channels,channel_layout,bit_rate,start_time,time_base,extradata_hash'
    return packet(['ffprobe','-v','error','-show_data_hash','sha256','-show_entries',
        'stream='+keys+':format=duration,size,bit_rate:format_tags=title,comment','-of','json',str(movie)])

def inspect_part(path,recipe,length):
    obj=inspect(path)
    assert len(obj['streams'])==1,obj
    d=obj['streams'][0]
    required=dict(codec_name='h264',profile='High',pix_fmt='yuv420p',color_range='tv',
                  color_space='bt709',color_transfer='bt709',color_primaries='bt709',
                  sample_aspect_ratio='1:1',field_order='progressive',time_base='1/60000',
                  width=recipe.width,height=recipe.height)
    for k,target in required.items():
        if d.get(k)!=target:raise ValueError((path,k,target,d.get(k)))
    assert Fraction(d['avg_frame_rate'])==recipe.rate and int(d['nb_frames'])==length//recipe.step,d
    assert abs(float(d['start_time']))<1e-6 and abs(float(d['duration'])-length/FPS)<.00001,d
    if not d.get('extradata_hash'):raise ValueError('Missing AVC configuration')
    return d

def roots(recipe):
    contents={p:digest(P/p) for p in MOTION_SOURCE}
    for path in sorted((P/'gl').iterdir()):
        if path.is_file():contents['gl/'+path.name]=digest(path)
    return {'recipe':asdict(recipe),'inputs':contents}

def key(data):
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()[:16]

def ffmpeg(level='warning'):
    return ['ffmpeg','-hide_banner','-nostdin','-v',level,'-nostats','-y','-threads','2',
            '-filter_threads','1','-filter_complex_threads','1']

def output_flags():
    return ['-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
            '-color_range','tv','-field_order','progressive','-video_track_timescale','60000','-movie_timescale','60000']

def command(out,q,start,stop):
    # RGB is full-range, display-referred Rec.709-primary color. Apply
    # the 709 Y'CbCr matrix and studio range before 4:2:0 subsampling.
    profile=['-c:v','libx264','-preset',q.preset,'-crf',str(q.crf),'-profile:v','high','-level:v','4.2',
             '-threads:v','2','-g','120','-keyint_min','1',
             '-x264-params','threads=2:lookahead-threads=1:sliced-threads=0:open-gop=0:scenecut=40:ref=3:bframes=2:b-adapt=1:aq-mode=2:aq-strength=0.82:rc-lookahead=24:colorprim=bt709:transfer=bt709:colormatrix=bt709']
    scale='scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,setsar=1,setparams=field_mode=prog:range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    keys=sorted({0,*[round((k-start)/q.step)*q.step for k in BEATS if start<k<stop]})
    profile+=['-force_key_frames',','.join(f'{k/FPS:.9f}' for k in keys)]
    return ffmpeg()+['-f','rawvideo','-framerate',str(q.rate),'-pixel_format','bgra','-video_size',f'{q.width}x{q.height}',
                    '-i','pipe:0','-an','-map','0:v:0','-vf',scale,'-fps_mode','cfr',*profile,*output_flags(),
                    '-map_metadata','-1','-movflags','+write_colr',str(out)]

def handover(recipe,parts,first,last,dest):
    """No interframe dependency, timebase or parameter mismatch at a join."""
    checks=[]
    edge=first
    for start,stop,path in parts:
        if start!=edge:raise ValueError('Missing interval')
        edge=stop
        checks.append(inspect_part(path,recipe,stop-start))
    assert edge==last and first<last
    if len(set(d['extradata_hash'] for d in checks))!=1:
        raise ValueError('AVC parameter sets differ')
    tmpdir=parts[0][-1].parent
    listing=tmpdir/'splices.ffconcat'
    lines=['ffconcat version 1.0']
    for start,stop,path in parts:
        if path.parent!=tmpdir:raise ValueError('Mixed source roots')
        lines.extend([f"file '{path.name}'",f'duration {(stop-start)/FPS:.9f}'])
    listing.write_text('\n'.join(lines)+'\n',encoding='ascii')
    credits=(P/'public.txt').read_text(encoding='utf8').strip()
    if 'file://' in credits or ':\\' in credits:raise ValueError('Public material contains an absolute local path')
    window=f'atrim=start_sample={first*800}:end_sample={last*800},asetpts=PTS-STARTPTS'
    cmd=ffmpeg()+['-f','concat','-safe','1','-auto_convert','0','-i',str(listing),'-i',str(AUDIO),
        '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
        '-c:v','copy','-video_track_timescale','60000','-movie_timescale','60000','-colorspace','bt709','-color_primaries','bt709',
        '-color_trc','bt709','-color_range','tv','-af',window,'-c:a','aac','-ar','48000',
        '-ac','2','-b:a','256k','-threads:a','1','-use_editlist','1','-movflags','+faststart+write_colr',
        '-metadata','title='+TITLE,'-metadata','comment='+credits,str(dest)]
    report=subprocess.run(cmd,capture_output=True)
    issues=report.stderr.decode('utf8','replace')
    (tmpdir/'mux.log').write_text(issues,encoding='utf8')
    if issues:print(issues[-1300:],flush=True)
    report.check_returncode()
    if re.search(r'non[\s-]?monoton|dts.*order|not matching|corrupt|invalid',issues,re.I):
        raise ValueError('Join or decoder warning, inspect mux.log')
    result=inspect(dest)
    streams=result['streams']
    assert len(streams)==2 and len({d['codec_type'] for d in streams})==2
    v=next(d for d in streams if d['codec_type']=='video')
    a=next(d for d in streams if d['codec_type']=='audio')
    assert all(abs(float(d['start_time']))<1.e-6 for d in streams)
    assert int(v['nb_frames'])==(last-first)//recipe.step and Fraction(v['avg_frame_rate'])==recipe.rate
    assert v['extradata_hash']==checks[0]['extradata_hash']
    assert abs(float(v['duration'])-(last-first)/FPS)<.0001
    assert abs(float(a['duration'])-(last-first)/FPS)<.00101
    assert int(a['sample_rate'])==48000 and int(a['channels'])==2
    return result

def checkpoints(q,first,last):
    if (first,last)==(1164,1458) and q.level=='sequence':return (1164,1316,1358,1458)
    if q.step==2 and first==0 and last==LENGTH:return (0,1010,1884,LENGTH)
    if q.level=='native' and first==0 and last==LENGTH:return SECTIONS
    if last-first>800:
        return (first,*[k for k in (1009,1884) if first<k<last],last)
    if last-first>280:
        cuts=[k for k in (431,596,1192,1316,1416,1884,2118,2353,2470) if first+90<k<last-90]
        if cuts:
            mid=min(cuts,key=lambda k:abs((first+last)/2-k))
            return (first,mid,last)
    return first,last

def squash(camera,recipe,start,stop,path):
    from fidelity import register
    log=path.with_suffix('.log')
    staged=path.with_suffix('.pending.mp4')
    cmd=command(staged,recipe,start,stop)
    wall=time.monotonic()
    stage=camera.stage
    first_read=stage.vram_reads
    first_sample=camera.exposures
    first_optics=stage.optical_samples
    with log.open('wb') as messages:
        runner=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=messages)
        try:
            last_ping=wall
            for k in range(start,stop,recipe.step):
                if k%60==0:guard.budget(P,10)
                frame=camera.draw(k)
                if frame.shape!=(recipe.height,recipe.width,4) or not frame.flags.c_contiguous:
                    raise ValueError((k,frame.shape))
                register(path.parent,k,frame,recipe.step)
                payload=memoryview(frame).cast('B')
                n=runner.stdin.write(payload)
                if n!=len(payload):raise OSError(f'Encoder short write at frame {k}')
                now=time.monotonic()
                if k==start or k==stop-recipe.step or now-last_ping>38:
                    if stage.garden is not None:
                        err=stage.garden.ctx.error
                        if err!='GL_NO_ERROR':raise RuntimeError(f'{k}: {err}')
                    speed=(1.+(k-start)/recipe.step)/max(.001,now-wall)
                    print(f'{k:4d}/{stop-recipe.step:4d} | {speed:.2f} fps | {now-wall:.1f}s | {guard.report(P)}',flush=True)
                    last_ping=now
            runner.stdin.close()
            code=runner.wait(timeout=200)
            if code:raise RuntimeError(f'libx264 returned {code}')
        except BaseException:
            if runner.poll() is None:
                runner.terminate()
                try:runner.wait(timeout=8)
                except subprocess.TimeoutExpired:runner.kill();runner.wait()
            messages.flush()
            print(log.read_text(encoding='utf8',errors='replace')[-1700:],flush=True)
            raise
    checks=inspect_part(staged,recipe,stop-start)
    staged.replace(path)
    data={'start':start,'stop':stop,'seconds':round(time.monotonic()-wall,3),
          'sha256':digest(path),'size':path.stat().st_size,
          'pictures':(stop-start)//recipe.step,'passes':camera.exposures-first_sample,
          'surface_samples':stage.optical_samples-first_optics,
          'readbacks':stage.vram_reads-first_read,'stream':checks}
    path.with_suffix('.json').write_text(json.dumps(data,indent=2))
    print(path.name,data['size'],'bytes',data['seconds'],'s',flush=True)
    return data

def working_copy(recipe,start,stop,part):
    meta=part.with_suffix('.json')
    if not part.exists() or not meta.exists():return None
    data=json.loads(meta.read_text())
    if data['start']!=start or data['stop']!=stop or data['size']!=part.stat().st_size:return None
    if digest(part)!=data['sha256']:return None
    d=inspect_part(part,recipe,stop-start)
    if d['extradata_hash']!=data['stream']['extradata_hash']:return None
    return data

def same_sections(r,start,stop,part):
    """Use one identical take on each side of the A/B reveal.

    Each common portion is already a closed GOP in the A proof. The
    interior of the insert is rendered twice at all 42 actual times.
    """
    import dataclasses,shutil
    from fidelity import points,filename
    other=dataclasses.replace(r,variant='A')
    source=BUILD/('passage-'+key(roots(other)))
    original=source/part.name
    info=working_copy(other,start,stop,original)
    if info is None:return None
    from_copy=part.with_suffix('.copy.mp4')
    shutil.copyfile(original,from_copy)
    if digest(from_copy)!=info['sha256']:raise ValueError('Checkpoint copy')
    from_copy.replace(part)
    for k in points(r.step):
        if start<=k<stop:
            p=filename(source,k)
            if p.exists():shutil.copyfile(p,filename(part.parent,k))
    shared=dict(info,shared_from='A-pass',seconds=0.,passes=0,surface_samples=0,readbacks=0)
    part.with_suffix('.json').write_text(json.dumps(shared,indent=2))
    return shared

def build(profile,first=None,last=None,tag=None,variant=None,crf=None,preset=None,fresh=False):
    import dataclasses
    guard.budget(P,10)
    if first is None:first=0
    if last is None:last=LENGTH
    if not 0<=first<last<=LENGTH:raise ValueError('Use absolute 60 Hz positions')
    r=PROFILES[profile]
    if variant:r=dataclasses.replace(r,variant=variant)
    if crf is not None:r=dataclasses.replace(r,crf=crf)
    if preset:r=dataclasses.replace(r,preset=preset)
    if first%r.step or last%r.step:raise ValueError('Align the interval to the screening rate')
    if not AUDIO.exists():raise FileNotFoundError('Prepare the stereo mix first')
    name=tag or profile
    if not re.fullmatch(r'[A-Za-z0-9_-]+',name):raise ValueError(name)
    if profile=='master':
        if first!=0 or last!=LENGTH:raise ValueError('The delivery must include the complete timeline')
        dest=P/'final.mp4'
    else:dest=REVIEW/(name+'.mp4')
    root=roots(r)
    folder=BUILD/(profile+'-'+key(root))
    folder.mkdir(exist_ok=True,parents=True)
    (folder/'recipe.json').write_text(json.dumps(root,indent=2))
    marks=tuple(sorted({(k//r.step)*r.step for k in checkpoints(r,first,last)}))
    camera=None
    wall=time.monotonic()
    chunks=[]
    notes=[]
    print('picture',r,'frames',marks,flush=True)
    try:
        for start,stop in zip(marks,marks[1:]):
            part=folder/f'images-{start:04d}-{stop:04d}.mp4'
            info=None if fresh else working_copy(r,start,stop,part)
            if info is None and not fresh and profile=='passage' and name=='B-pass' and r.variant=='B':
                if (start,stop) in ((1164,1316),(1358,1458)):
                    info=same_sections(r,start,stop,part)
            if info is not None:print('verified checkpoint',part.name,flush=True)
            else:
                if camera is None:camera=Camera(r.width,r.quality,r.level,r.variant)
                info=squash(camera,r,start,stop,part)
            chunks.append((start,stop,part))
            notes.append({k:info[k] for k in ('start','stop','seconds','pictures','passes','surface_samples','readbacks','size','sha256')})
    finally:
        if camera:camera.close()
    temp=folder/(name+'.candidate.mp4')
    guard.budget(P,10)
    file=handover(r,chunks,first,last,temp)
    temp.replace(dest)
    stats=dict(profile=profile,recipe=asdict(r),start=first,stop=last,
               duration=(last-first)/60.,parts=notes,source=key(root),score=digest(AUDIO),
               sha256=digest(dest),size=dest.stat().st_size,seconds=round(time.monotonic()-wall,3))
    (REVIEW/f'{name}-build.json').write_text(json.dumps(stats,indent=2))
    print(dest.name,stats['size'],'bytes',stats['sha256'],stats['seconds'],'s',flush=True)
    return dest

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('profile',choices=tuple(PROFILES))
    parser.add_argument('--first',type=int)
    parser.add_argument('--last',type=int)
    parser.add_argument('--tag')
    parser.add_argument('--variant',choices=('A','B'))
    parser.add_argument('--crf',type=float)
    parser.add_argument('--preset',choices=('medium','fast','faster','veryfast'))
    parser.add_argument('--fresh',action='store_true')
    build(**vars(parser.parse_args()))
