"""One uninterrupted H.264 stream for each requested cut. Run via projects/queue_run.py.
The only full-resolution image stores are the two reusable raster surfaces.
"""
from draw import D,A,OUT,CACHE,guard
import os,sys,time,json,subprocess,hashlib
from dataclasses import dataclass,asdict
from clockwork import FPS
from sources import sf,SPF,SR
from exposure import Lens
import level
@dataclass(frozen=True)
class Plan:
    name:str
    lo:int
    hi:int
    width:int
    shutter:str
    preset:str
    crf:float
    dest:str
    @property
    def height(self):return self.width*9//16
    @property
    def duration(self):return (self.hi-self.lo)/FPS
    @property
    def candidate(self):return CACHE/(self.name+'-candidate.mp4')
    @property
    def output(self):return D/self.dest
    @property
    def journal(self):return CACHE/(self.name+'-write.json')
    @property
    def audio(self):return CACHE/('mix.wav' if self.name!='challenge' else 'challenge.wav')
PLANS={
'challenge':Plan('challenge',1544,2024,1280,'master','veryfast',16.0,'proof/challenge.mp4'),
'preview':Plan('preview',0,2700,960,'preview','veryfast',16.0,'preview.mp4'),
'final':Plan('final',0,2700,1920,'master','fast',15.0,'final.mp4')}
KEYS=(155,331,483,634,672,691,786,937,1089,1207,1241,1544,1657,1695,1847,1942,
      1999,2150,2302,2440,2512,2598)
TITLE='Piplet / Bell Street'
def checksum(p):
    with p.open('rb') as fp:
        h=hashlib.sha256()
        for b in iter(lambda:fp.read(1<<19),b''):h.update(b)
        return h.hexdigest()
def commit(temp,path):
    # A Windows reader can briefly keep the old report open for inspection.
    for retry in range(24):
        try:
            os.replace(temp,path)
            return
        except PermissionError:
            if retry==23:raise
            time.sleep(.075)
def note(path,values):
    temp=path.with_suffix('.tmp')
    temp.write_text(json.dumps(values,indent=2,ensure_ascii=False)+'\n','utf-8')
    commit(temp,path)
def fingerprints(p):
    scenes=('draw brand enamel bell clockwork sources score level instrument opening kit pulse '
            'sequence hold geometry sprocket cycle rider portrait city ride arcade sleeve finish exposure').split()
    sources=[D/(q+'.py')for q in scenes]
    sources+=[CACHE/(q+'.png')for q in ('cap','ball','rod')]
    sources+=[CACHE/(f'F{w}.ttf')for w in (420,490,560,610)]
    sources+=[p.audio,D/'public.txt',A/'sources.json']
    return {f.relative_to(D).as_posix():checksum(f)for f in sources}
def source_check():
    receipt=json.loads((A/'sources.json').read_text('utf-8'))
    for f,data in receipt.items():
        p=A/f
        if not p.exists() or checksum(p).lower()!=data['sha256'].lower():
            raise ValueError(f'Check the recorded source {p}.')
def audio(p,rebuild=False):
    guard.budget(D,10)
    take=CACHE/'mix.wav'
    token=CACHE/'audio-state.json'
    deps=[D/(x+'.py')for x in ('level','score','clockwork','sources')]+[A/'sources.json']
    state={q.name:checksum(q)for q in deps}
    if not rebuild and token.exists() and take.exists():
        found=json.loads(token.read_text('utf-8'))
        if found['code']==state and found['file']==checksum(take):
            print('Using the verified mix.',flush=True)
        else:rebuild=True
    else:rebuild=True
    if rebuild:
        level.master()
        note(token,dict(code=state,file=checksum(take)))
    if p.audio!=take:
        y,sr=sf.read(take,start=p.lo*SPF,frames=(p.hi-p.lo)*SPF,dtype='float32')
        sf.write(p.audio,y,sr,subtype='PCM_24')
    with sf.SoundFile(p.audio)as f:
        assert len(f)==(p.hi-p.lo)*SPF and f.channels==2 and f.samplerate==SR
def args(p):
    force=','.join(f'{(v-p.lo)/FPS:.8f}'for v in KEYS if p.lo<v<p.hi)
    vf=('scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
        ':in_range=pc:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,setfield=prog,'
        'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
    settings=('force-cfr=1:colorprim=bt709:transfer=bt709:colormatrix=bt709:'
              'rc-lookahead=18:ref=3:bframes=3:lookahead-threads=1')
    credits=(D/'public.txt').read_text('utf-8-sig').strip()
    return ['ffmpeg','-hide_banner','-y','-loglevel','warning','-nostdin',
        '-filter_threads','1','-filter_complex_threads','1','-f','rawvideo','-pixel_format','bgra',
        '-video_size',f'{p.width}x{p.height}','-framerate',str(FPS),'-threads','1','-i','pipe:0',
        '-threads','1','-i',str(p.audio),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
        '-vf',vf,'-fps_mode','passthrough','-pix_fmt','yuv420p','-c:v','libx264','-preset',p.preset,
        '-tune','animation','-crf',str(p.crf),'-profile:v','high','-level:v','4.2',
        '-g','120','-keyint_min','1','-force_key_frames',force,'-threads:v','2','-x264-params',settings,
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
        '-video_track_timescale','60000','-c:a','aac','-b:a','256k','-ac','2','-ar',str(SR),
        '-threads:a','1','-metadata','title='+TITLE,'-metadata','comment='+credits,
        '-movflags','+faststart+write_colr',str(p.candidate)]
def write(p):
    guard.budget(D,10)
    draw=Lens(p.width,p.shutter)
    print(f'{p.name} {p.width}x{p.height} {p.duration:.3f}s @ {FPS}fps',flush=True)
    job={'plan':asdict(p),'f':p.lo-1,'seconds':0.,'states':0,'status':'opening',
         'inputs':fingerprints(p)}
    note(p.journal,job)
    t0=time.perf_counter()
    log=CACHE/(p.name+'-encode.log')
    with log.open('wb') as out:
        proc=subprocess.Popen(args(p),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=out,
                 creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for i,f in enumerate(range(p.lo,p.hi)):
                if i%90==0:guard.budget(D,10)
                pixels=draw.draw(f)
                proc.stdin.write(memoryview(pixels).cast('B'))
                if i%90==0 or f==p.hi-1:
                    elapsed=time.perf_counter()-t0
                    job.update(f=f,seconds=round(elapsed,2),states=draw.nstates,status='writing')
                    note(p.journal,job)
                    print(f'{p.name}: {f}  {i+1}/{p.hi-p.lo} frames  {draw.nstates} states  '
                          f'{elapsed:6.1f}s  {(i+1)/elapsed:5.2f} fps',flush=True)
            proc.stdin.close()
            result=proc.wait()
            if result:raise RuntimeError('ffmpeg exit '+str(result))
        except BaseException:
            try:proc.stdin.close()
            except Exception:pass
            try:proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                proc.terminate();proc.wait()
            job.update(status='interrupted');note(p.journal,job)
            out.flush();print(log.read_text('utf-8',errors='replace')[-2500:],flush=True)
            raise
    job.update(status='encoded',sha256=checksum(p.candidate),bytes=p.candidate.stat().st_size)
    note(p.journal,job)
    print(log.read_text('utf-8',errors='replace')[-1300:],flush=True)
def complete_color_tag(p,job):
    # Some FFmpeg builds write 2-2-1 in the container despite 1-1-1 in the SPS.
    # Repair exactly those two unspecified fields in the 19-byte colr box,
    # leaving offsets and every packet untouched. The SPS is verified separately.
    import struct
    tag=struct.Struct('>I8sHHHB')
    old=tag.pack(19,b'colrnclx',2,2,1,0)
    new=tag.pack(19,b'colrnclx',1,1,1,0)
    with p.candidate.open('r+b')as fp:
        head=fp.read(1<<20)
        ix=head.find(old)
        if ix<0:return
        if not (head.find(b'moov')<head.find(b'avcC')<ix<head.find(b'mdat') and
                head.count(old)==1 and not head.count(new)):
            raise ValueError('Check the colr atom in the faststart header.')
        fp.seek(ix)
        fp.write(new)
    job.update(sha256=checksum(p.candidate),completed_colr_fields=True)
    note(p.journal,job)
    print('Completed two unspecified nclx fields. No video or audio packets changed.',flush=True)
def finish(p):
    from verify import inspect_film
    job=json.loads(p.journal.read_text('utf-8'))
    if job['plan']!=asdict(p) or job['status']!='encoded' or job['sha256']!=checksum(p.candidate):
        raise ValueError('The candidate does not match the recorded export.')
    if job['inputs']!=fingerprints(p):
        raise ValueError('The scene or soundtrack changed after the write began.')
    complete_color_tag(p,job)
    report=inspect_film(p,p.candidate)
    report.update(sha256=job['sha256'],bytes=job['bytes'],name=p.dest,states=job['states'],
        code_and_materials=job['inputs'])
    if p.name=='final':
        report['poster']={'sha256':checksum(D/'poster.jpg'),'bytes':(D/'poster.jpg').stat().st_size,
                          'frame':report['visual']['poster']}
    commit(p.candidate,p.output)
    note(OUT/(p.name+'-report.json'),report)
    job.update(status='verified')
    note(p.journal,job)
    print(f'Saved {p.output.name}  {report["bytes"]} bytes  {report["sha256"]}',flush=True)
def run():
    import argparse
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('cut',choices=list(PLANS))
    parser.add_argument('--mix',action='store_true',help='Rebuild the soundtrack even if sources match')
    parser.add_argument('--resume',action='store_true',help='Inspect an existing, complete candidate')
    opt=parser.parse_args()
    p=PLANS[opt.cut]
    for folder in (CACHE,OUT):folder.mkdir(exist_ok=True)
    source_check()
    if not opt.resume:
        audio(p,opt.mix);write(p)
    finish(p)
if __name__=='__main__':run()
