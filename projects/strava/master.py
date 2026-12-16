"""Resumable picture finishing for the 98-beat film.
Launch each 1080p section as its own job in projects/queue_run.py. Every subframe
is a pure function of the timeline, including the continuous camera moves that
cross a chunk boundary.
"""
from pathlib import Path
import argparse,hashlib,json,sys,subprocess
from fractions import Fraction
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
from deliver import mux,board,FRAMES,FPS,V
BARS=(0,16,36,50,66,82,98)
FRAMES_AT=tuple(round(Fraction(60*FPS*b,132)) for b in BARS)
NAMES=('opening','activity','play','chase','summit','wordmark')
ART=('render.py','sequence.py','cut.py','flight.py','alps.py','alps.glsl','ribbon.glsl','art.py','device.py','device.glsl','ride.py','ride.glsl','mechanics.py','lodges.py','lodges.glsl',
     'fast.py','titles.py','titles.glsl','arrival.py','crest.py','bridge.py','shoe.py','matchcuts.py','ridge.py','ridge.glsl')
def digest(p):
    with open(p,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def call(*args,folder=ROOT):
    command=[str(a) for a in args]
    print(' '.join(command),flush=True)
    subprocess.run(command,cwd=folder,check=True)
def prove(path,count,w):
    meta=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets',
           '-show_entries','packet=pts,dts,duration,flags:stream=codec_name,profile,width,height,time_base,r_frame_rate,nb_frames,pix_fmt,color_range,color_space,color_transfer,color_primaries,sample_aspect_ratio,field_order',
           '-of','json',str(path)]))
    stream=meta['streams'][0]
    required=dict(codec_name='h264',width=w,height=w*9//16,r_frame_rate='60/1',pix_fmt='yuv420p',
                  sample_aspect_ratio='1:1',field_order='progressive',color_range='tv',color_space='bt709',color_transfer='bt709',color_primaries='bt709')
    for key,value in required.items():
        if stream.get(key)!=value:raise ValueError((path,key,stream.get(key),value))
    packets=meta['packets']
    if len(packets)!=count or 'K' not in packets[0]['flags']:raise ValueError((path,'frame count or first key'))
    step=1/Fraction(stream['time_base'])/FPS
    if step.denominator!=1:raise ValueError('Fractional packet period')
    interval=int(step)
    timestamps=sorted(p['pts'] for p in packets)
    base_dts=packets[0]['dts']
    for i,(pts,packet) in enumerate(zip(timestamps,packets)):
        if pts!=interval*i or packet['duration']!=interval or packet['dts']!=base_dts+interval*i:
            raise ValueError(f'Irregular frame {i} at {pts} in {path.name}')
    return {'stream':stream,'frames':len(packets),'ticks_per_frame':interval,'first_dts':base_dts,'sha256':digest(path)}
def output_folder(key):
    if not key.replace('-','').isalnum():raise ValueError('Use a simple build name')
    p=ROOT/'cache'/key
    p.mkdir(parents=True,exist_ok=True)
    return p
def render_slice(opts,folder,stream=None):
    j=NAMES.index(opts.section)
    start,stop=FRAMES_AT[j:j+2]
    tmp=folder/(opts.section+'.work.mp4')
    final=folder/(opts.section+'.mp4')
    names={f:digest(ROOT/f) for f in ART}
    if stream is None:
        call(sys.executable,'-u',ROOT/'render.py','--width',opts.width,'--first',start,'--last',stop,
                 '--crf',opts.crf,'--samples',opts.samples,'--shutter',opts.shutter,'--out',tmp)
    else:stream(start,stop,tmp)
    info=prove(tmp,stop-start,opts.width)
    info.update(section=opts.section,start=start,stop=stop,crf=opts.crf,shutter=opts.shutter,samples=opts.samples,renderer=names)
    tmp.replace(final)
    final.with_suffix('.json').write_text(json.dumps(info,indent=2),'utf8')
    print(final.name,info['frames'],'verified frames',flush=True)
def assemble(opts,folder):
    lines=['ffconcat version 1.0']
    checks=[]
    for j,key in enumerate(NAMES):
        guard.budget(ROOT)
        p=folder/(key+'.mp4')
        stamp=json.loads(p.with_suffix('.json').read_text('utf8'))
        n=FRAMES_AT[j+1]-FRAMES_AT[j]
        actual=prove(p,n,opts.width)
        if stamp['sha256']!=actual['sha256']:raise ValueError(f'Edited chunk {key} needs a new check')
        lines.extend(["file '"+p.name+"'",f'duration {n/FPS:.12f}'])
        checks.append(stamp)
    (folder/'picture.ffconcat').write_text('\n'.join(lines)+'\n','ascii')
    tmp=folder/'picture.work.mp4'
    call('ffmpeg','-hide_banner','-nostdin','-v','error','-y','-threads','2','-f','concat','-safe','1','-i','picture.ffconcat',
        '-map','0:v:0','-c:v','copy','-video_track_timescale','15360','-movflags','+faststart',tmp,folder=folder)
    actual=prove(tmp,FRAMES,opts.width)
    silent=folder/'picture.mp4'
    tmp.replace(silent)
    track=ROOT/opts.mix
    out=ROOT/opts.out
    if not track.exists():call(sys.executable,'-u',ROOT/'score.py','--out',track)
    info=mux(silent,track,out)
    result=prove(out,FRAMES,opts.width)
    revisions={name:sorted(set(ch['renderer'].get(name,'missing') for ch in checks)) for name in ART}
    changed=[name for name,versions in revisions.items() if len(versions)>1]
    result.update(parts=checks,picture=actual,mix_sha256=digest(track),audio=info['streams'][1],
                  renderer_revisions=revisions,changed_between_parts=changed)
    if changed:print('Source changes between sections',changed,flush=True)
    (V/(out.stem+'-build.json')).write_text(json.dumps(result,indent=2),'utf8')
    board(out,V/(out.stem+'-board.jpg'))
    print('Verified timestamps and packet durations of',out.name,flush=True)
def poster(opts):
    source=ROOT/opts.out
    portrait=ROOT/opts.poster
    if opts.frame<0 or opts.frame>=FRAMES:raise ValueError('Frame outside picture')
    call('ffmpeg','-v','error','-nostdin','-y','-ss',f'{opts.frame/FPS:.9f}','-threads','2','-i',source,
        '-filter_threads','2','-vf','scale=in_color_matrix=bt709:out_range=full:flags=accurate_rnd+full_chroma_int,format=yuvj444p',
        '-frames:v','1','-an','-q:v','1','-threads','2',portrait)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('section',choices=(*NAMES,'join','poster'))
    p.add_argument('--key',default='master')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--shutter',type=float,default=152.)
    p.add_argument('--crf',type=int,default=14)
    p.add_argument('--mix',default='cache/mix.wav')
    p.add_argument('--out',default='final.mp4')
    p.add_argument('--frame',type=int,default=2364)
    p.add_argument('--poster',default='poster.jpg')
    opts=p.parse_args()
    guard.budget(ROOT)
    if opts.section=='join':assemble(opts,output_folder(opts.key))
    elif opts.section=='poster':poster(opts)
    else:render_slice(opts,output_folder(opts.key))
