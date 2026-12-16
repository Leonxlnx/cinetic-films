"""Small proof, reviewed cut and native master. Encode in the shared queue only."""
from film import *
import dataclasses,statistics

FILTER=('scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:'
  'flags=bicubic+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,setsar=1,'
  'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
TAG=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']
MOVE=['-video_track_timescale','60000','-movie_timescale','60000','-movflags','+faststart+write_colr']
KEYS=(0,133,209,325,356,387,488,622,744,864,916,1036,1121,1194,1329,1391,1543,1627,1718,1911,1998,2073,2147,2295,2362,2491,2519,2575,2603)
VISUAL=('build','vector','motion','opening','reed','ui','craft','connection','duet','reprise','performance','finale','listening','film','rhythm')
TITLE='Rive — What if play listened back?'

@dataclasses.dataclass(frozen=True)
class Job:
    name:str
    h:int
    crf:float
    mode:str
    start:int=0
    stop:int=2700
    @property
    def w(self):return round(self.h*16/9)
    @property
    def cache(self):return P/(self.name+'-picture.mp4')
    @property
    def ticket(self):return N/(self.name+'-cache.json')
    @property
    def count(self):return self.stop-self.start
    @property
    def seconds(self):return self.count/60
    def digest(self):
        dig=hashlib.sha256(str(self).encode('utf-8'))
        for p in [*(D/(v+'.py') for v in VISUAL),M/'feeds-A.npy',A/'Mono.ttf',A/'Inter.ttf']:
            dig.update(sha(p).encode('ascii'))
        return dig.hexdigest()
def get_job(name):
    if name=='trial':return Job('trial',540,15.2,'preview',620,1218)
    if name=='preview':return Job('preview',720,15.7,'preview')
    if name=='final':return Job('final',1080,14.4,'native')
    raise ValueError(name)
def verify_cache(job,path):
    record=probe(path)
    st=record['streams'][0]
    assert int(st['width'])==job.w and int(st['height'])==job.h,st
    assert st['codec_name']=='h264' and st['profile']=='High',st
    assert st['r_frame_rate']=='60/1' and st['avg_frame_rate']=='60/1',st
    assert abs(float(st['duration'])-job.seconds)<.00001
    assert int(st['nb_frames'])==job.count
    assert st['pix_fmt']=='yuv420p' and st['color_space']=='bt709' and st['color_range']=='tv',st
    assert st['color_primaries']=='bt709' and st['color_transfer']=='bt709',st
    return record
def picture(job,force=False):
    """One continuous bitstream so there are no joins or changes of parameter set."""
    guard.budget(D,10)
    identifier=job.digest()
    if not force and job.cache.exists() and job.ticket.exists():
        t=read(job.ticket)
        if t['digest']==identifier and t['stream']==sha(job.cache):
            verify_cache(job,job.cache)
            print('Verified picture checkpoint',job.cache.name,flush=True)
            return
    preflight=job.name not in ('final','answer')
    keyframes=','.join(f'{(q-job.start)/60:.8f}' for q in sorted(set(KEYS+(job.start,))) if job.start<=q<job.stop)
    dest=P/(job.name+'-writing.mp4')
    params=('colorprim=bt709:transfer=bt709:colormatrix=bt709:'
        'aq-mode=2:aq-strength=0.82:ref=3:bframes=3:rc-lookahead=20:'
        'lookahead-threads=1:sliced-threads=0:open-gop=0')
    # The graphic surfaces are already display-encoded RGB, graded at full range.
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin',
        '-threads','1','-filter_threads','1','-f','rawvideo','-pix_fmt','rgba',
        '-s:v',f'{job.w}x{job.h}','-framerate','60','-i','pipe:0',
        '-map','0:v:0','-an','-vf',FILTER,'-fps_mode','passthrough',
        '-c:v','libx264','-preset','veryfast' if preflight else 'medium',
        '-profile:v','high','-level:v','4.0' if preflight else '4.2',
        '-crf',str(job.crf),'-threads','2','-g','120','-keyint_min','1',
        '-force_key_frames',keyframes,'-maxrate','22M','-bufsize','24M',
        '-x264-params',params,'-pix_fmt','yuv420p','-chroma_sample_location','left',
        *TAG,*MOVE,str(dest)]
    art=Renderer(job.h,job.mode)
    # Force font resolution before allocating the encoder.
    layout('What if play listened back?')
    start=time.monotonic();cpu_draw=0.;io_time=0.;trace=[]
    stamp=now()
    print('picture',str(job),'samples',sum(gate(i,job.mode)[0] for i in range(job.start,job.stop)),flush=True)
    err=N/(job.name+'-encoder.log')
    with err.open('wb') as log:
        enc=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=log,
             creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for i,f in enumerate(range(job.start,job.stop)):
                if not i%120:guard.budget(D,10)
                a=time.monotonic()
                px=art.exposed(f)
                b=time.monotonic()
                assert px.flags.c_contiguous
                sent=enc.stdin.write(memoryview(px).cast('B'))
                if sent!=px.nbytes:raise OSError(f'short frame {f} at {sent}')
                d=time.monotonic()
                cpu_draw+=b-a;io_time+=d-b
                trace.append((round((b-a)*1000,3),round((d-b)*1000,3)))
                if (i+1)%180==0 or i+1==job.count:
                    current=d-start
                    speed=(i+1)/current
                    eta=(job.count-i-1)/speed
                    print(f'{job.name} {i+1}/{job.count} through {f} | {speed:.2f} fps | {current:.1f} s | {eta:.1f} s remaining',flush=True)
            enc.stdin.close()
            result=enc.wait()
            if result:raise RuntimeError('x264 failed with '+str(result))
        except BaseException:
            if enc.poll() is None:enc.terminate();enc.wait()
            log.flush()
            print(err.read_text(encoding="utf-8",errors="replace")[-1400:],flush=True)
            raise
    seconds=time.monotonic()-start
    verify_cache(job,dest)
    dest.replace(job.cache)
    save(job.ticket,dict(created=stamp,ended=now(),digest=identifier,stream=sha(job.cache),frames=job.count,
          elapsed=round(seconds,2),draw=round(cpu_draw,2),io=round(io_time,2),fps=round(job.count/seconds,3)))
    save(N/(job.name+'-timings.json'),trace)
    print('picture committed',job.cache.stat().st_size,seconds,flush=True)
def join(job,dest,music=None,name=TITLE,public=True):
    """Preserve the audited AAC edit list by stream copy. Use 48 kHz AAC for short tests."""
    tmp=P/(dest.stem+'-joining.mp4')
    sound=music if music else M/'master.m4a'
    codec=['-c:a','copy'] if sound.suffix=='.m4a' else ['-c:a','aac','-b:a','256k','-ac','2','-ar','48000']
    note=(D/'public.txt').read_text(encoding='utf-8').strip() if public else 'Private music test. Black Light by Nihilore. https://www.nihilore.com/house | CC BY 4.0 https://creativecommons.org/licenses/by/4.0/ | Excerpted, edited and mixed for comparison.'
    ff(['-i',job.cache,'-i',sound,'-map','0:v:0','-map','1:a:0','-c:v','copy',
        *codec,'-metadata','title='+name,'-metadata','comment='+note,
        *TAG,*MOVE,tmp])
    data=verify_cache(job,tmp)
    audio=data['streams'][1]
    assert int(audio['start_pts'])==0 and int(audio['sample_rate'])==48000
    assert abs(float(audio['duration'])-job.seconds)<.001
    tmp.replace(dest)
    print(dest.name,dest.stat().st_size,sha(dest),flush=True)
def outputs(job,force=False):
    picture(job,force)
    if job.name=='trial':
        join(job,P/'score-a.mp4',M/'try-coming-home.wav',TITLE+' · A')
        join(job,P/'score-b.mp4',M/'try-black-light.wav',TITLE+' · B',False)
        return
    join(job,D/(job.name+'.mp4'))
def run(name,force=False):
    j=get_job(name)
    outputs(j,force)
    guard.budget(D,10)
    from witness import review
    review(j)
if __name__=='__main__':
    run(sys.argv[1], '--new-picture' in sys.argv)
