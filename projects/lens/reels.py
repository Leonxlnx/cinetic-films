"""One chapter per receipt. All ranges use the absolute 60 fps timeline.

Use the workspace serial queue for the write modes. A lost session can resume
after every completed chapter. New picture versions coexist with old ones.
"""
from pathlib import Path
from fractions import Fraction
import argparse,hashlib,time,sys,subprocess as sp,os,json,re,platform
D=Path(__file__).resolve().parent
P=D.parent
sys.path.insert(0,str(P))
import guard
guard.gentle()
FPS=60
RATE=48000
N=2676
SAMPLES=RATE//FPS
TAKES=(0,228,519,734,1200,1516,1826,1968,2325,N)
NAMES=('rain','lanterns','door','device','wire','bowl','impact','writing','clear')
KEEP=((1,162),(291,469),(617,721),(883,1007,1050),(1231,1347,1463),(1663,1797),(1842,1912),(2224,2307),(2384,2429,2593))
ESTIMATE=(83,204,117,220,157,92,76,254,103)
FEATURES=('moderngl','numpy','scipy','skia-python','Pillow','uharfbuzz','opencv-python-headless')
COMMON='reels.py expose.py light.py surface.glsl collect.glsl finish.glsl print.glsl ../ink.py'
TYPE='lettering.py type/googlesans.ttf type/delagothicone.ttf'
SIGN='neon.py drops.py street.glsl source/city2.jpg'
LAMP=TYPE+' '+SIGN+' lantern.py market.glsl'
KIOSK=SIGN+' shop.py dusk.glsl source/restaurant2.jpg source/lift5.jpg'
RAIN=LAMP+' streetstart.py calligraphy.py city.glsl first.glsl source/city0.jpg'
TRAY='broth.py capillary.py swirl.py pen.py thread.py drops.py vapour.py table.glsl focused.glsl brothdrop.glsl source/noodles8.jpg source/city0.jpg'
PARTS=(
    RAIN,RAIN,LAMP+' '+KIOSK+' noren.py device.py',
    TYPE+' '+KIOSK+' controls.py device.py device.glsl exposure.glsl',
    SIGN+' dining.py',
    SIGN+' dining.py food.glsl vapour.py brothdrop.glsl source/noodles1.jpg',
    TRAY,TRAY,TYPE+' glass.py mist.glsl brothdrop.glsl source/play-icon.png source/city0.jpg')
MIX=('middle.py','music.py','score.py','audio/neon.mp3')
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as src:
        for chunk in iter(lambda:src.read(1024*1024),b''):h.update(chunk)
    return h.hexdigest()
def dump(path,obj):
    tmp=path.with_suffix('.partial.json')
    tmp.write_text(json.dumps(obj,ensure_ascii=False,indent=2)+'\n','utf8')
    os.replace(tmp,path)
def read(path):return json.loads(path.read_text('utf8'))
def key(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def stamps(names):
    return {name:digest(D/name) for name in sorted(set(names))}
def programs():
    from importlib.metadata import version,PackageNotFoundError
    v={'python':platform.python_version()}
    for package in (*FEATURES,'opencv-python','soundfile','pyloudnorm'):
        try:v[package]=version(package)
        except PackageNotFoundError:pass
    v['ffmpeg']=sp.check_output(['ffmpeg','-version']).splitlines()[0].decode('utf8')
    return v
def probe(path,*opts):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json',*opts,str(path)]))
def inspect(path,width,frames,with_audio=False):
    data=probe(path,'-show_streams')
    videos=[s for s in data['streams'] if s['codec_type']=='video']
    audios=[s for s in data['streams'] if s['codec_type']=='audio']
    if len(videos)!=1 or len(audios)!=int(with_audio):
        raise ValueError(f'Unexpected streams in {path.name}.')
    video=videos[0]
    required=dict(codec_name='h264',pix_fmt='yuv420p',color_space='bt709',color_range='tv',
        sample_aspect_ratio='1:1',field_order='progressive',color_transfer='bt709',color_primaries='bt709',
        width=width,height=width*9//16,nb_frames=str(frames))
    differences={k:(v,video.get(k)) for k,v in required.items() if video.get(k)!=v}
    if differences or Fraction(video['avg_frame_rate'])!=FPS:
        raise ValueError(f'Picture mismatch for {path.name} {differences}')
    if abs(float(video['start_time']))>1e-5:raise ValueError('Picture starts late.')
    if with_audio:
        audio=audios[0]
        if abs(float(audio['start_time']))>1e-5:raise ValueError('Score starts late.')
        if (audio.get('codec_name'),int(audio['sample_rate']),audio['channels'])!=('aac',RATE,2):
            raise ValueError('Audio must be AAC, 48 kHz, stereo.')
        if abs(float(audio['duration'])-N/FPS)>1/RATE:
            raise ValueError('Audio duration is incorrect.')
    points=probe(path,'-select_streams','v:0','-show_entries','packet=pts,duration','-show_packets')['packets']
    period=1/Fraction(video['time_base'])/FPS
    if len(points)!=frames:raise ValueError('Unexpected packet count.')
    for i,p in enumerate(sorted(points,key=lambda x:int(x['pts']))):
        if int(p['pts'])!=i*period or int(p['duration'])!=period:
            raise ValueError(f'Irregular presentation time at frame {i}.')
    return data['streams']
def take(f):
    for i,(l,r) in enumerate(zip(TAKES,TAKES[1:])):
        if l<=f<r:return i
    raise IndexError(f)
def taps(f,draft=False):
    if draft:return 2
    # Longer integrations at high speed. Same .49-frame open shutter.
    for l,r in ((57,85),(218,238),(1328,1353),(1367,1381),(1510,1533),
                (1549,1568),(1733,1757),(2288,2318)):
        if l<=f<r:return 8
    for l,r in ((14,41),(241,267),(377,431),(519,548),(650,688),(1160,1203),(1278,1328),
                (1381,1413),(1568,1582),(1835,1863),(1996,2037),(2400,2444)):
        if l<=f<r:return 6
    if f>2556:return 3
    return 4
def stream(i,width,crf):
    refs=COMMON.split()+PARTS[i].split()
    if i==3:
        refs.extend(p.relative_to(D).as_posix() for p in (D/'type/icons').glob('*.svg'))
    if 'vapour.py' in refs:
        import vapour
        cache=vapour.cache_name()
        if not cache.is_file():raise RuntimeError('Bake the steam volume first with vapour.py.')
        refs.append(cache.relative_to(D).as_posix())
    l,r=TAKES[i:i+2]
    return dict(name=NAMES[i],first=l,end=r,width=width,height=width*9//16,
        fps=FPS,crf=crf,fine=(width==1920),shutters=[taps(f,width!=1920) for f in range(l,r)],
        inputs=stamps(refs))
class Chapter:
    def __init__(self,index,args):
        self.index=index
        self.name=NAMES[index]
        self.data=stream(index,args.width,args.crf)
        self.id=key(self.data)
        self.base=D/'out'/'reels'/f'{self.name}-{self.id[:16]}'
        self.file=self.base.with_suffix('.mp4')
        self.receipt=self.base.with_suffix('.json')
    def ready(self):
        try:
            rec=read(self.receipt)
            return (rec['key']==self.id==key(rec['sequence']) and rec['movie']==digest(self.file))
        except (OSError,ValueError,KeyError):return False
    def render(self,stage,args):
        from expose import frame,video_cmd,Image
        self.base.parent.mkdir(parents=True,exist_ok=True)
        started=time.monotonic()
        sequence=self.data
        start,end=sequence['first'],sequence['end']
        print('Exposing',self.name,start,end,self.id[:16],flush=True)
        tmp=self.base.with_suffix('.partial.mp4')
        cmd=video_cmd(args.width,args.crf,tmp)
        if args.width==1920:
            cmd[cmd.index('-preset')+1]='medium'
            cmd[-1:-1]=['-profile:v','high','-level:v','4.2']
        job=sp.Popen(cmd,stdin=sp.PIPE)
        raw=[];timing=[];captures=[]
        try:
            for j,f in enumerate(range(start,end)):
                guard.budget(D)
                t0=time.monotonic()
                x=frame(stage,'travel',f,sequence['shutters'][j],1)
                job.stdin.write(x)
                raw.append(hashlib.sha256(x).hexdigest())
                timing.append(round(time.monotonic()-t0,5))
                if f in KEEP[self.index]:
                    path=self.base.with_suffix(f'.{f:04}.png')
                    Image.fromarray(x).save(path,compress_level=2)
                    captures.append(path.name)
                if j%90==0 or f+1==end:
                    print(f,round(time.monotonic()-started,2),guard.report(D),flush=True)
        finally:
            job.stdin.close()
            if job.wait():raise RuntimeError('Encoder failed.')
        if key(stream(self.index,args.width,args.crf))!=self.id:
            raise RuntimeError('Picture inputs changed mid-chapter. Preserving the previous version.')
        probe_data=inspect(tmp,args.width,end-start)
        if self.file.exists() and digest(tmp)!=digest(self.file):
            alt=self.base.with_suffix(f'.{digest(self.file)[:16]}.mp4')
            if not alt.exists():os.replace(self.file,alt)
        os.replace(tmp,self.file)
        rec=dict(name=self.name,key=self.id,sequence=sequence,movie=digest(self.file),video=probe_data[0],
                 elapsed=round(time.monotonic()-started,2),programs=programs(),gpu=stage.ctx.info['GL_RENDERER'],
                 rgb=raw,seconds=timing,captures=captures)
        dump(self.receipt,rec)
        print(self.name,rec['elapsed'],self.file.stat().st_size,rec['movie'],flush=True)
def score_inputs(cues):
    return stamps([*MIX,*['audio/'+c['file'] for c in cues]])
def mix():
    from music import compose,sf,FS
    # Keep every sound decision tied to its source bytes.
    before=stamps([*MIX,*[p.relative_to(D).as_posix() for p in (D/'audio').glob('*.ogg')]])
    s=compose()
    y=s.finish()
    if len(y)!=SAMPLES*N:raise ValueError('Unexpected mix duration.')
    inputs=score_inputs(s.cues)
    if any(v!=before[k] for k,v in inputs.items()):raise RuntimeError('Sound inputs changed during assembly.')
    name='mix-'+key(inputs)[:16]
    out=D/'out';out.mkdir(exist_ok=True)
    file=out/f'{name}.wav'
    tmp=out/f'{name}.partial.wav'
    sf.write(tmp,y,FS,subtype='PCM_24')
    if file.exists() and digest(tmp)!=digest(file):
        raise RuntimeError('Same score sources produced different audio. Keep and investigate both.')
    os.replace(tmp,file)
    cues=out/f'{name}-cues.json'
    dump(cues,s.cues)
    log=dict(inputs=inputs,file=file.name,sha256=digest(file),cues=cues.name,cues_sha256=digest(cues),
            samples=len(y),rate=FS,programs=programs(),arrangement=s.arrangement)
    dump(file.with_suffix('.json'),log)
    dump(out/'score-index.json',dict(receipt=file.with_suffix('.json').name,sha256=digest(file.with_suffix('.json'))))
    print('Mixed',file,len(y),len(s.cues),flush=True)
    return validate_mix()
def validate_mix():
    out=D/'out'
    token=read(out/'score-index.json')
    path=out/token['receipt']
    if digest(path)!=token['sha256']:raise RuntimeError('Score receipt changed.')
    log=read(path)
    cues=out/log['cues']
    if (digest(cues)!=log['cues_sha256'] or digest(out/log['file'])!=log['sha256']
        or score_inputs(read(cues))!=log['inputs']):raise RuntimeError('Mix inputs changed. Rebuild the score.')
    return log
def local_audio(src):
    import wave
    with wave.open(str(src),'rb') as f:
        if (f.getframerate(),f.getnchannels(),f.getnframes())!=(RATE,2,SAMPLES*N):
            raise ValueError('Expected 44.6 seconds of stereo 48 kHz PCM WAV.')
    return dict(file=str(src.resolve()),sha256=digest(src),local=True)
def join(args,chapters):
    where=D/'out'/'masters';where.mkdir(parents=True,exist_ok=True)
    score=local_audio(args.score) if args.score else validate_mix()
    sound=D/'out'/score['file']
    lines=['ffconcat version 1.0']
    clips=[]
    for clip in chapters:
        if not clip.ready():raise RuntimeError('Incomplete or outdated chapter '+clip.name)
        l,r=TAKES[clip.index:clip.index+2]
        inspect(clip.file,args.width,r-l)
        lines.extend([f'file {clip.file.name}',f'duration {(r-l)/FPS:.10f}'])
        clips.append(dict(name=clip.name,id=clip.id,movie=clip.file.name,sha256=digest(clip.file),
                          receipt=clip.receipt.name,receipt_sha256=digest(clip.receipt)))
    name=args.name
    if not re.fullmatch('[a-zA-Z0-9_-]+',name):raise ValueError('Use a short plain name.')
    manifest=D/'out/reels'/f'{name}.ffconcat'
    dst=where/f'{name}.mp4'
    if dst.exists():raise RuntimeError('Use a different output name for a new assembly.')
    manifest.write_text('\n'.join(lines)+'\n','ascii')
    tmp=where/f'{name}.partial.mp4'
    sp.run(['ffmpeg','-v','error','-y','-filter_threads','2','-f','concat','-safe','1','-i',str(manifest),
        '-i',str(sound),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),
        '-threads','2','-metadata','title=A word in Tokyo · Google Lens','-movflags','+faststart',str(tmp)],check=True)
    streams=inspect(tmp,args.width,N,True)
    if digest(sound)!=score['sha256']:raise RuntimeError('Sound changed during assembly.')
    if any(not c.ready() for c in chapters):raise RuntimeError('A chapter changed during assembly.')
    os.replace(tmp,dst)
    report=dict(file=dst.name,sha256=digest(dst),bytes=dst.stat().st_size,score=score,programs=programs(),
                width=args.width,crf=args.crf,streams=streams,boundaries=TAKES,chapters=clips)
    dump(dst.with_suffix('.json'),report)
    print('Assembled',dst,report['bytes'],report['sha256'],flush=True)
def run(args):
    started=time.monotonic()
    stage=None
    weight=.0
    if args.mix:mix()
    if args.chapters:
        for name in args.chapters:
            i=NAMES.index(name)
            clip=Chapter(i,args)
            if args.status:
                print(name,clip.id[:16],'ready' if clip.ready() else 'pending',flush=True)
                continue
            if clip.ready():
                print(name,'current',flush=True)
                continue
            elapsed=time.monotonic()-started
            estimate=ESTIMATE[i]*(1. if args.width==1920 else .293)
            if weight and elapsed+estimate*max(1.,elapsed/weight)>args.budget:
                print('Queue turn over. Run the same command to continue.',flush=True)
                return
            if stage is None:
                from expose import Stage
                stage=Stage(args.width,args.width==1920)
            clip.render(stage,args)
            weight+=estimate
    if args.join:join(args,[Chapter(i,args) for i in range(len(NAMES))])
def options():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--width',type=int,choices=(384,512,640,768,960,1920),default=1920)
    p.add_argument('--crf',type=float,default=16.75)
    p.add_argument('--chapters',nargs='+',choices=NAMES)
    p.add_argument('--all',action='store_true')
    p.add_argument('--mix',action='store_true')
    p.add_argument('--join',action='store_true')
    p.add_argument('--score',type=Path,help='An existing cleared 48 kHz stereo WAV in place of the production mix.')
    p.add_argument('--name',default='night')
    p.add_argument('--status',action='store_true')
    p.add_argument('--budget',type=float,default=889.)
    args=p.parse_args()
    if args.all or args.status and not args.chapters:args.chapters=NAMES
    if args.status and (args.mix or args.join):p.error('Status is read only.')
    return args
if __name__=='__main__':run(options())
