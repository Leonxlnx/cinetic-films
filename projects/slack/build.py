"""Deterministic 60 fps picture, progress receipts and a scored MP4 master.

Run only as a queue ticket. Each picture section closes before the next
opens. Interrupted work can resume from any section whose content hash,
codec parameters, timing and source receipt still agree.
"""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import argparse, csv, json, os, time, subprocess, hashlib, importlib
from dataclasses import dataclass
import area,exposure,blade
from stock import Stage,script_receipt,crc
from shutter import FPS,LENGTH,STOP,exposure as shots,summary as shutter_summary

TOOLS='ffmpeg'
PROBE='ffprobe'
TITLE='Slack huddles'
SECONDS=45.
MUSIC_RATE=48000
TICKS=60000
CACHE=D/'cache'
SCORE=CACHE/'score.wav'
AAC=CACHE/'score.m4a'
PROOF=D/'proof'
REPORT=D/'reports'
FILTERS=('scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp:'
         'in_range=full:out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1,'
         'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
BASE=['-hide_banner','-v','error','-nostdin','-threads','1','-filter_threads','1']
X264='scenecut=40:keyint=180:min-keyint=24:open-gop=0:force-cfr=1:aq-mode=3:aq-strength=0.77'
PROFILE='high'

@dataclass(frozen=True)
class Cut:
    name:str
    width:int
    crf:float
    preset:str
    points:tuple
    file:str
    @property
    def height(self):return self.width*9//16
    @property
    def frames(self):return self.points[-1]-self.points[0]
    @property
    def path(self):return D/self.file
    @property
    def out(self):return CACHE/self.name
    @property
    def seconds(self):return self.frames/FPS
    @property
    def start(self):return self.points[0]

CUTS={
    'blue':Cut('blue',960,15.2,'veryfast',(1020,1362),'proof/blue.mp4'),
    'preview':Cut('preview',960,15.2,'veryfast',(0,600,1196,1615,2087,2700),'preview.mp4'),
    'master':Cut('master',1920,14.4,'veryfast',(0,600,1196,1615,2087,2567,2700),'final.mp4')
}

def now():return time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())

def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def save(path,data):
    temp=path.with_name(path.name+'.tmp')
    temp.write_text(json.dumps(data,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    temp.replace(path)
def read(path):return json.loads(Path(path).read_text('utf-8-sig'))

def command(cut,path):
    return [TOOLS,*BASE,'-f','rawvideo','-pix_fmt','bgra','-s:v',f'{cut.width}x{cut.height}',
        '-framerate',str(FPS),'-i','pipe:0','-an','-map','0:v:0',
        '-vf',FILTERS,'-pix_fmt','yuv420p','-fps_mode','passthrough',
        '-c:v','libx264','-preset',cut.preset,'-crf',str(cut.crf),'-profile:v',PROFILE,
        '-level:v','4.2','-threads','3','-x264-params',X264,
        '-field_order','progressive','-color_range','tv','-colorspace','bt709',
        '-color_primaries','bt709','-color_trc','bt709','-chroma_sample_location','left',
        '-tag:v','avc1','-video_track_timescale',str(TICKS),'-movie_timescale',str(TICKS),
        '-movflags','+write_colr','-metadata','title='+TITLE,'-y',str(path)]

def characteristics(path):
    return json.loads(subprocess.check_output([PROBE,'-v','error','-show_format','-show_streams',
        '-show_data_hash','sha256','-of','json',str(path)]))

def confirm_video(cut,path,n):
    r=characteristics(path)
    v=next(s for s in r['streams'] if s['codec_type']=='video')
    expect={'width':cut.width,'height':cut.height,'codec_name':'h264','profile':'High',
        'codec_tag_string':'avc1','field_order':'progressive','r_frame_rate':'60/1',
        'avg_frame_rate':'60/1','sample_aspect_ratio':'1:1','pix_fmt':'yuv420p',
        'color_range':'tv','color_space':'bt709','color_transfer':'bt709',
        'color_primaries':'bt709','start_pts':0,'nb_frames':str(n),
        'time_base':'1/60000','duration_ts':n*1000}
    mismatches={k:[v.get(k),expected] for k,expected in expect.items() if v.get(k)!=expected}
    if mismatches:raise RuntimeError('Picture parameters '+json.dumps(mismatches))
    if not v.get('extradata_hash'):raise RuntimeError('Missing AVC configuration')
    return v

def inspect_timing(path,n,points):
    cmd=[PROBE,'-v','error','-select_streams','v:0','-show_packets',
            '-show_entries','packet=pts,dts,duration,flags','-of','json',str(path)]
    packets=json.loads(subprocess.check_output(cmd))['packets']
    assert len(packets)==n,(len(packets),n)
    assert sorted(p['pts'] for p in packets)==list(range(0,n*1000,1000))
    assert {p.get('duration') for p in packets}=={1000}
    assert all(b['dts']-a['dts']==1000 for a,b in zip(packets,packets[1:]))
    keys=sorted(p['pts']//1000 for p in packets if 'K' in p['flags'])
    needed=[q-points[0] for q in points[:-1]]
    assert all(f in keys for f in needed),(keys,needed)
    return dict(first_pts=min(p['pts'] for p in packets),pts_step=1000,dts_step=1000,
                timebase=TICKS,packet_count=n,keyframes=keys,chapters=needed)

def setup(cut):
    guard.budget(D,10)
    for path in (cut.out,cut.path.parent,PROOF,REPORT):path.mkdir(exist_ok=True,parents=True)
    public=(D/'public.txt').read_text('utf-8').strip()
    assert 'Boulevard' in public and 'JMHBM' in public and 'creativecommons.org/licenses/by/4.0/' in public
    assert 'Slack Technologies, Inc.' in public and 'Independent' in public
    score=read(CACHE/'score-ledger.json')
    assert sha(SCORE)==score['hash']
    if cut.frames==LENGTH:
        sound=read(CACHE/'score-hearing.json')
        assert sha(AAC)==sound['stream_sha256']
        assert sound['input_pcm_sha256']==score['hash']
    inputs=script_receipt()
    inputs.update(command=command(cut,Path('section.mp4')),
        ffmpeg=subprocess.check_output([TOOLS,'-version']).decode('utf-8','replace').splitlines()[0])
    token=hashlib.sha256(json.dumps(inputs,sort_keys=True).encode()).hexdigest()
    save(cut.out/'inputs.json',dict(sha256=token,dependencies=inputs))
    return token,public

def piece(cut,start,end,token,stage):
    stem=f'{start:04d}-{end:04d}'
    path=cut.out/(stem+'.mp4')
    part=cut.out/(stem+'.writing.mp4')
    receipt=cut.out/(stem+'.json')
    pulse=cut.out/(stem+'.csv')
    n=end-start
    if receipt.exists() and path.exists() and pulse.exists():
        r=read(receipt)
        if r['inputs']==token and r['sha256']==sha(path) and r['pulse_sha256']==sha(pulse):
            v=confirm_video(cut,path,n)
            assert v['extradata_hash']==r['avc']
            print('Recover',stem,flush=True)
            return r
    print('Begin',stem,now(),flush=True)
    start_time=time.perf_counter();cpu_start=time.process_time()
    start_count=stage.count
    hold=None
    start_at=now()
    with pulse.open('w',newline='',encoding='utf-8') as f:
        log=csv.writer(f)
        log.writerow(['position','coverage_samples','source_crc32','time_ms'])
        proc=subprocess.Popen(command(cut,part),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
                              stderr=None,bufsize=2**20*8)
        try:
            for i in range(start,end):
                if i%120==0:
                    guard.budget(D,10)
                    if i>start:
                        elapsed=time.perf_counter()-start_time
                        print(f'{cut.name} {i}/{LENGTH}  section {(i-start)/elapsed:.2f} fps, {elapsed:.1f} s',flush=True)
                t0=time.perf_counter()
                frame=stage.frame(i)
                mark=crc(frame)
                if i>=STOP:
                    if hold is None:hold=mark
                    assert hold==mark,'Motion after the signature lock'
                frame_bytes=memoryview(frame).cast('B')
                sent=proc.stdin.write(frame_bytes)
                if sent!=len(frame_bytes):raise OSError('Incomplete input frame')
                log.writerow([i,len(shots(i)),mark,round(1000.*(time.perf_counter()-t0),3)])
        finally:
            try:proc.stdin.close()
            finally:code=proc.wait()
        if code:raise subprocess.CalledProcessError(code,proc.args)
    v=confirm_video(cut,part,n)
    part.replace(path)
    audit=dict(start=start,end=end,frames=n,file=path.name,sha256=sha(path),bytes=path.stat().st_size,
              pulse_sha256=sha(pulse),avc=v['extradata_hash'],inputs=token,begin_utc=start_at,
              end_utc=now(),shutter_samples=stage.count-start_count,
              elapsed_s=round(time.perf_counter()-start_time,3),
              raster_cpu_s=round(time.process_time()-cpu_start,3),stationary_tail_crc32=hold)
    save(receipt,audit)
    print('Sealed',stem,audit['elapsed_s'],'seconds',audit['bytes'],'bytes',flush=True)
    return audit

def audio_input(cut):
    if cut.frames==LENGTH:return AAC
    a=cut.out/'score.m4a'
    # Frame boundaries at 60 fps are exact multiples of 800 samples.
    i=cut.start*800;j=(cut.start+cut.frames)*800
    subprocess.run([TOOLS,*BASE,'-i',str(SCORE),'-map','0:a:0','-af',
        f'atrim=start_sample={i}:end_sample={j},asetpts=PTS-STARTPTS',
        '-c:a','aac','-b:a','256k','-ar','48000','-ac','2','-threads','1','-y',str(a)],check=True)
    return a

def mux(cut,sections,notice):
    assert len({r['avc'] for r in sections})==1,'Mixed AVC configuration'
    lists=cut.out/'join.ffconcat'
    lines=['ffconcat version 1.0']
    for r in sections:
        lines.extend(['file '+r['file'],f"duration {r['frames']/FPS:.10f}"])
    lists.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    title=TITLE if cut.frames==LENGTH else TITLE+' — Pencil and answer study'
    temp=cut.out/'checked.mp4'
    audio=audio_input(cut)
    subprocess.run([TOOLS,*BASE,'-xerror','-f','concat','-safe','1','-i',str(lists),
         '-i',str(audio),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
         '-map_chapters','-1','-c','copy','-video_track_timescale',str(TICKS),
         '-movie_timescale',str(TICKS),'-movflags','+faststart+write_colr','-metadata',
         'title='+title,'-metadata','comment='+notice,'-y',str(temp)],check=True)
    v=confirm_video(cut,temp,cut.frames)
    r=characteristics(temp)
    assert r['format']['tags']['title']==title
    assert r['format']['tags']['comment']==notice
    assert abs(float(r['format']['duration'])-cut.seconds)<1e-5
    a=next(s for s in r['streams'] if s['codec_type']=='audio')
    assert a['start_pts']==0 and a['channels']==2 and a['codec_name']=='aac'
    assert a['duration_ts']==cut.frames*800 and a['time_base']=='1/48000',a
    timing=inspect_timing(temp,cut.frames,cut.points)
    # Strictly decode every access unit, including each recovered chapter.
    subprocess.run([TOOLS,*BASE,'-xerror','-err_detect','explode','-threads','3','-i',str(temp),
            '-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    temp.replace(cut.path)
    receipt=dict(file=cut.file,frames=cut.frames,seconds=cut.seconds,bytes=cut.path.stat().st_size,
        sha256=sha(cut.path),sound_sha256=sha(audio),codec=v['extradata_hash'],
        sections=sections,container=r['format']['format_name'],keyframes=timing['keyframes'],
        pts=timing,strict_decode=True,finished=now())
    print('Ready',receipt['file'],receipt['bytes'],receipt['sha256'],flush=True)
    save(REPORT/(cut.name+'-receipt.json'),receipt)
    return receipt

def build(cut):
    token,notice=setup(cut)
    shutter_summary()
    stage=Stage(cut.width,True)
    sections=[]
    for a,b in zip(cut.points,cut.points[1:]):sections.append(piece(cut,a,b,token,stage))
    current,_=setup(cut)
    if current!=token:raise RuntimeError('Rendering inputs changed during this ticket')
    return mux(cut,sections,notice)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('stage',choices=CUTS)
    args=p.parse_args()
    build(CUTS[args.stage])
