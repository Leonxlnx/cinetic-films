"""Common FFmpeg and ISO BMFF checks for the Codex launch film."""
from base import *
from dataclasses import asdict
from collections import Counter
import os,subprocess
import re,struct
from fractions import Fraction
import datetime
from pathlib import Path
FPS=60
SECS=45
POSITIONS=2700
AUDIO_RATE=48000
AUDIO_FRAMES=2160000
TITLE='Codex desktop app | Point to it.'
FFMPEG=['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','2','-filter_threads','1','-filter_complex_threads','1']
FFPROBE=['ffprobe','-v','error','-threads','2']
def stamp():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def public():return (H/'public.txt').read_text('utf-8-sig').strip()
def ffinfo(path):
    def get(options):
        run=subprocess.run(FFPROBE+options+['-of','json',str(path)],stdout=subprocess.PIPE,check=True)
        return json.loads(run.stdout)
    stream=get(['-show_streams','-show_format'])
    packets=get(['-show_packets','-show_entries','packet=stream_index,pts,dts,duration,flags,pos'])
    return stream,packets['packets']
def boxes(path):
    length=path.stat().st_size
    with path.open('rb') as f:
        out=[]
        start=0
        while start+8<=length:
            f.seek(start)
            size,t=struct.unpack('>I4s',f.read(8))
            if size==0:size=length-start
            if size==1:size=struct.unpack('>Q',f.read(8))[0]
            assert size>=8 and start+size<=length
            out.append((t.decode('latin1'),start,size))
            start+=size
        assert start==length
    return out
def video_flags(width,crf=None,preset=None):
    hd=width==1920
    conversion=(
        'scale=w=iw:h=ih:in_range=full:out_range=tv:out_color_matrix=bt709:'
        'flags=lanczos+accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,'
        'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    )
    flags=['-vf',conversion,
           '-c:v','libx264','-preset',preset or 'faster','-tune','animation',
           '-profile:v','high','-level:v','4.2','-pix_fmt','yuv420p',
           '-x264-params','threads=2:lookahead-threads=1:ref=3:bframes=3:aq-mode=3:aq-strength=0.82',
           '-threads:v','2','-crf',str(crf or (14.2 if hd else 14.0)),
           '-g','100','-keyint_min','1','-sc_threshold','35',
           '-force_key_frames','expr:eq(n,45)+eq(n,964)+eq(n,1543)+eq(n,1937)+eq(n,2075)+eq(n,2598)',
           '-fps_mode:v','passthrough',
           '-colorspace','bt709','-color_range','tv','-color_primaries','bt709','-color_trc','bt709',
           '-video_track_timescale','60000']
    return flags
def encode_cmd(spec,dest,crf=None,preset=None):
    width,height=spec.size
    return (FFMPEG+['-y','-xerror','-stats_period','90',
           '-f','rawvideo','-pix_fmt','rgb24','-s:v',f'{width}x{height}','-framerate',str(FPS),'-i','pipe:0',
           '-threads','1','-i','mix.wav','-map','0:v:0','-map','1:a:0','-map_metadata','-1']
           +video_flags(width,crf,preset)+
           ['-c:a','aac','-b:a','256k','-ac','2','-ar','48000','-threads:a','1',
            '-metadata','title='+TITLE,'-metadata','comment='+public(),
            '-movflags','+faststart+write_colr',here(dest)])
def packet_summary(path,size):
    """Check exact stream and packet clocks, codec flags, public credit and faststart."""
    report,entries=ffinfo(path)
    tracks=report['streams']
    assert len(tracks)==2
    v,a=tracks
    checks={}
    def test(name,actual,expected):
        checks[name]=actual
        if actual!=expected:raise ValueError((name,actual,expected))
    for k,target in {
        'codec_name':'h264','profile':'High','codec_type':'video',
        'width':size[0],'height':size[1],'sample_aspect_ratio':'1:1','pix_fmt':'yuv420p',
        'color_range':'tv','color_space':'bt709','color_transfer':'bt709',
        'color_primaries':'bt709','field_order':'progressive','r_frame_rate':'60/1',
        'avg_frame_rate':'60/1','start_pts':0,'nb_frames':'2700',
    }.items():test('video.'+k,v.get(k),target)
    for k,target in {'codec_name':'aac','profile':'LC','codec_type':'audio','channels':2,
             'channel_layout':'stereo','sample_rate':'48000','start_pts':0}.items():
        test('audio.'+k,a.get(k),target)
    test('video.duration',str(Fraction(v['time_base'])*int(v['duration_ts'])),'45')
    test('audio.duration',str(Fraction(a['time_base'])*int(a['duration_ts'])),'45')
    test('file.duration',float(report['format']['duration']),45.0)
    test('file.title',report['format']['tags']['title'],TITLE)
    test('file.comment',report['format']['tags']['comment'].strip().replace('\r\n','\n'),public())
    atoms=boxes(path)
    order=[i[0]for i in atoms]
    test('faststart',order.index('moov')<order.index('mdat'),True)
    vp=[p for p in entries if p['stream_index']==v['index']]
    ap=[p for p in entries if p['stream_index']==a['index']]
    step=Fraction(1,FPS)/Fraction(v['time_base'])
    test('packet.video.count',len(vp),POSITIONS)
    test('packet.video.pts',sorted(p['pts']for p in vp)==[j*step for j in range(POSITIONS)],True)
    test('packet.video.dts',all(p['dts']-q['dts']==step for p,q in zip(vp[1:],vp[:-1])),True)
    test('packet.video.duration',all(p['duration']==step for p in vp),True)
    test('packet.audio.steps',all(p['pts']==q['pts']+q['duration'] for p,q in zip(ap[1:],ap[:-1])),True)
    test('packet.audio.end',ap[-1]['pts']+ap[-1]['duration'],AUDIO_FRAMES)
    keyframes=sorted(round(p['pts']/step)for p in vp if 'K'in p['flags'])
    result=dict(checks=checks,codec_level=v.get('level'),atoms=atoms,keyframes=keyframes,
                video_bps=v.get('bit_rate'),audio_bps=a.get('bit_rate'),
                first_audio=ap[0],last_audio=ap[-1],bytes=path.stat().st_size,
                sha256=sign(path),stamp=stamp())
    print('clock',size,checks['file.duration'],len(vp),'frames',len(ap),'sound packets',len(keyframes),'keys',
          round(path.stat().st_size/(1024**2),3),'MiB',flush=True)
    return result
def validate_stems():
    receipt=load(H/'sound.json')
    assert receipt['additive_residual']==0 and receipt['samples']==AUDIO_FRAMES and receipt['channels']==2
    for stem,value in receipt['stems'].items():
        assert value==sign(H/(stem+'.wav')),stem
    assert receipt['preset']=='c'
    return receipt
def dependencies():
    # Keep mutable editorial notes and study scripts outside the picture recipe.
    import sys
    modules=[]
    for module in list(sys.modules.values()):
        p=getattr(module,'__file__',None)
        if p:
            name=Path(p)
            if name.parent.resolve()==H and name.suffix=='.py':
                modules.append(name)
    items=set(modules+[Path(__file__),H.parent/'guard.py'])
    for glob in ('*.glsl','*.vert'):items.update(H.glob(glob))
    for name in ('app.png','type.png','type.json'):items.add(CACHE/name)
    items.update(H.parent/'assets'/p for p in ['Text.ttf','Semibold.ttf','Display.ttf'])
    items.update((RAW/'mono.ttf',H/'public.txt',H/'mix.wav'))
    for variant in ('hover','index'):
        for name in ('motion.js','aster.css'):items.add(H/'example'/variant/'src'/name)
    return {here(p):sign(p)for p in sorted(items)}
def digest(table):return hashlib.sha256(json.dumps(table,sort_keys=True).encode()).hexdigest()
