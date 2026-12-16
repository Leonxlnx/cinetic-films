"""Deterministic picture and sound delivery for Wefto.

Run from the shared workspace root through projects/queue_run.py. Do not start
a second job while a render is pending. This file is the only movie writer.
"""
from project import *
from dataclasses import dataclass,asdict,replace
import argparse,hashlib,json,time,re

TITLE='Wefto • Sunday Fetch'
SOUND=D/'cache/master.wav'
KEYS=(0,54,232,420,503,651,862,1067,1194,1380,1554,1678,1882,2004,2223,2400,2446,2528,2584)
RANGE_FILTER=('scale=in_range=full:out_range=tv:out_color_matrix=bt709:'
              'flags=lanczos+accurate_rnd+full_chroma_inp+full_chroma_int,'
              'format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:'
              'color_trc=bt709:colorspace=bt709')
READ_FILTER=('scale=in_range=tv:out_range=full:in_color_matrix=bt709:'
             'flags=lanczos+accurate_rnd+full_chroma_int,format=bgr24')

@dataclass(frozen=True)
class Plan:
    name:str
    file:str
    width:int
    first:int=0
    stop:int=COUNT
    aperture:str='master'
    crf:float=14.
    preset:str='fast'
    alternate:bool=False
    @property
    def height(self):return self.width*9//16
    @property
    def count(self):return self.stop-self.first
    @property
    def seconds(self):return self.count/FPS
    @property
    def path(self):return D/self.file
    @property
    def temporary(self):return self.path.with_name(self.name+'.working.mp4')

PROOF=Plan('relay','media/relay.mp4',1280,1134,1674,'master',15.,'veryfast')
OPTION=replace(PROOF,name='alternate',first=1326,file='scratch/alternate.mp4',alternate=True)
PREVIEW=Plan('preview','preview.mp4',1280,0,COUNT,'preview',16.,'veryfast')
MASTER=Plan('final','final.mp4',W)
PROFILES={'proof':PROOF,'alternate':OPTION,'preview':PREVIEW,'master':MASTER}

def credit():
    p=D/'public.txt'
    data=p.read_text('utf-8-sig')
    body=' '.join(data.split())
    if not body or any(v in body.lower()for v in ('projects/','raycast','\\','file:','private')):
        raise ValueError('Check the public credits.')
    return body

def hash_file(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for unit in iter(lambda:f.read(1024*1024),b''):h.update(unit)
    return h.hexdigest()
def save_log(path,record):
    path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
def sources():
    # Keep a project-relative record of the scripts and input materials
    # paired with this cut. An editorial change can be checked against
    # the proof even if the earlier sources have since been revised.
    paths=[D/'public.txt',D/'edit.json',D/'font'/'plusjakartasans.ttf',SOUND]
    paths.extend((D/'cache').glob('knit-*.png'))
    paths.extend(D.glob('*.py'))
    result={p.relative_to(D).as_posix():hash_file(p) for p in sorted(paths) if p.is_file()}
    return result
def inspect(path):
    raw=qrun(['ffprobe','-v','error','-show_entries','stream:format','-of','json',path],stdout=sp.PIPE).stdout
    return json.loads(raw.decode('utf-8-sig'))

def command(plan):
    p=plan
    assert 0<=p.first<p.stop<=COUNT and p.width%32==0
    forced=','.join(f'{(n-p.first)/FPS:.8f}'for n in KEYS if p.first<=n<p.stop)
    trim=f'atrim=start_sample={p.first*800}:end_sample={p.stop*800},asetpts=N/SR/TB'
    title=TITLE if p.name=='final' else TITLE+' • '+p.name.capitalize()
    return [
        'ffmpeg','-hide_banner','-nostdin','-v','warning','-y','-filter_threads','1',
        '-threads','1','-f','rawvideo','-pixel_format','bgra','-video_size',f'{p.width}x{p.height}',
        '-framerate',str(FPS),'-color_range','pc','-i','pipe:0',
        '-threads','1','-i',str(SOUND),'-map','0:v:0','-map','1:a:0',
        '-map_metadata','-1','-map_chapters','-1','-vf',RANGE_FILTER,'-af',trim,
        '-c:v','libx264','-preset',p.preset,'-tune','animation','-crf',str(p.crf),
        '-profile:v','high','-level:v','4.2','-refs','3','-bf','3','-g','120','-keyint_min','12',
        '-threads:v','2','-x264-params','lookahead-threads=1:aq-mode=2:aq-strength=0.82:'
              'colorprim=bt709:transfer=bt709:colormatrix=bt709',
        '-force_key_frames',forced or '0','-fps_mode:v','cfr','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
        '-chroma_sample_location','left','-video_track_timescale','60000',
        '-c:a','aac','-b:a','256k','-ac','2','-ar','48000','-threads:a','1',
        '-metadata','title='+title,'-metadata','comment='+credit(),
        '-metadata:s:v:0','handler_name=Picture','-metadata:s:a:0','handler_name=Music and sound',
        '-movflags','+faststart+write_colr','-f','mp4',str(p.temporary)]

def timing(plan,path):
    report=inspect(path)
    streams=report['streams']
    assert len(streams)==2
    v,a=streams
    def check_fields(stream,target):
        for k,r in target.items():
            if str(stream.get(k))!=str(r):raise ValueError((k,stream.get(k),r))
    check_fields(v,dict(width=plan.width,height=plan.height,codec_name='h264',profile='High',
        pix_fmt='yuv420p',field_order='progressive',sample_aspect_ratio='1:1',
        color_range='tv',color_space='bt709',color_transfer='bt709',color_primaries='bt709',
        time_base='1/60000',r_frame_rate='60/1',avg_frame_rate='60/1',nb_frames=plan.count,
        start_pts=0,duration_ts=plan.count*1000))
    check_fields(a,dict(codec_name='aac',sample_rate=48000,channels=2,channel_layout='stereo',
        start_pts=0,time_base='1/48000',duration_ts=plan.count*800))
    assert abs(float(report['format']['duration'])-plan.seconds)<.00001
    tags=report['format']['tags']
    assert tags['comment']==credit() and tags['title'].startswith(TITLE)
    return report

def export(plan):
    from film import Raster,MAIN,ALTERNATE
    assert SOUND.is_file()
    check()
    target=plan.path
    outlog=D/'scratch'/f'{plan.name}-encode.log'
    engine=Raster(plan.width,plan.aperture,ALTERNATE if plan.alternate else MAIN)
    cmd=command(plan)
    record=sources()
    start=utc()
    t0=time.perf_counter()
    reports=[]
    print(start,'writing',plan.name,plan.width,plan.height,plan.count,'positions',flush=True)
    with outlog.open('wb') as log:
        proc=sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=log,
                      bufsize=1024*1024,creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
        try:
            for index in range(plan.count):
                frame=index+plan.first
                if index%120==0:check()
                y=engine.picture(frame)
                assert y.flags.c_contiguous and y.nbytes==plan.width*plan.height*4
                block=memoryview(y).cast('B')
                n=proc.stdin.write(block)
                if n!=y.nbytes:raise RuntimeError('Short pipe write at '+str(frame))
                if (index+1)%120==0 or index==plan.count-1:
                    delta=time.perf_counter()-t0
                    speed=(index+1)/max(1e-8,delta)
                    eta=(plan.count-index-1)/speed
                    reports.append(dict(frame=frame,draws=engine.draws,elapsed=round(delta,3),
                                        fps=round(speed,3),seconds_left=round(eta,2)))
                    print(utc(),plan.name,frame,f'{speed:.2f} fps, {eta:.0f} s left',flush=True)
            proc.stdin.close()
            rc=proc.wait()
            if rc:raise RuntimeError('FFmpeg returned '+str(rc))
        except BaseException:
            if proc.poll() is None:proc.kill()
            proc.wait()
            log.flush()
            print(outlog.read_text('utf-8',errors='replace')[-2400:],flush=True)
            raise
        finally:
            engine.close()
    info=timing(plan,plan.temporary)
    digest=hash_file(plan.temporary)
    size=plan.temporary.stat().st_size
    data=dict(plan=asdict(plan),start=start,finish=utc(),bytes=size,sha256=digest,progress=reports,
              picture_filter=RANGE_FILTER,inputs=record,info=info)
    # Paths in the ffprobe dump are project-local. Omit them from reports.
    data['info']['format']['filename']=target.name
    save_log(D/'proof'/f'{plan.name}-encode.json',data)
    if plan.name=='final' and size>85*1024**2:print('File size needs review.',flush=True)
    plan.temporary.replace(target)
    print(utc(),target.name,size,digest,flush=True)
    return data

def rebuild_audio():
    import mix,sync
    mix.full()
    sync.verify(D/'scratch/aac-test.m4a',D/'scratch/test-matches.json',report=D/'scratch/test-search.json')

def run(names,audio=False,review=True,poster=None,crf=None,prepare=False):
    if prepare:
        import registration,collateral,handover
        registration.write()
        changes=handover.report()
        print(utc(),'largest artwork differences',
              [(v['position'],v['above9'])for v in changes if v['above9']>100],flush=True)
        check()
        collateral.export_outputs()
        check()
    if audio or prepare:rebuild_audio()
    for name in names:
        plan=PROFILES[name]
        if crf is not None:plan=replace(plan,crf=crf)
        export(plan)
        if review:
            import inspect_film as viewer
            viewer.check_movie(plan,poster)
            check()
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('stage',choices=list(PROFILES),nargs='+')
    args.add_argument('--audio',action='store_true',help='Recreate the score and recheck AAC')
    args.add_argument('--prepare',action='store_true',help='Check the design, export the four invitations and rebuild sound')
    args.add_argument('--encode-only',action='store_true',help='Skip post-encode contact sheets')
    args.add_argument('--poster',type=int)
    args.add_argument('--crf',type=float)
    a=args.parse_args()
    run(a.stage,a.audio,not a.encode_only,a.poster,a.crf,a.prepare)
