"""The offline, resumable conform. Always run this job under projects/queue_run.py."""
from projection import *
from dataclasses import dataclass
import argparse,subprocess,shlex,tempfile,os
from foley import MIXFILE,HZ,SPF,sample,measure,gain,shade,tame,master,place,empty,samples,fadex,roll,tone
import soundfile as sf

OUT=P/'proof'
RUN=P/'checkpoints'
TITLE='Next Stop, Harbor'
SOLO='An independent study of Codex'
RATIOS=(60,1)
POSTER=1994
# All joins occur on 100 ms boundaries, exact in a microsecond concat timeline.
CHAPTERS=[(0,942,'through'),(942,1608,'replay'),(1608,2238,'crossing'),(2238,2520,'return')]
TAILS={'local':(2520,2700,'identity'),'public':(2520,2700,'crest')}
# The scored, medium-size test covers project -> code -> terminal -> train.
PROOF=(558,1062,'change')
ENV=os.environ.copy()
ENV['OMP_NUM_THREADS']='1'
ENV['OPENBLAS_NUM_THREADS']='1'
ENV['MKL_NUM_THREADS']='1'

def write_json(path,o):
    temp=path.with_suffix(path.suffix+'.temp')
    temp.write_text(json.dumps(o,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    temp.replace(path)
def file_sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as file:
        while piece:=file.read(1024**2):h.update(piece)
    return h.hexdigest()
def run(cmd,inp=None):
    r=subprocess.run([str(x) for x in cmd],input=inp,capture_output=True,env=ENV)
    if r.returncode:raise RuntimeError(' '.join(str(x) for x in cmd)+'\n'+r.stderr.decode('utf-8',errors='replace')[-2400:])
    return r.stdout
def streaminfo(path):
    return json.loads(run(['ffprobe','-v','error','-show_format','-show_streams',
                  '-show_data_hash','sha256','-of','json',path]))
def work(cmd):
    return ['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','2','-filter_threads','1','-y']+cmd
def validate_image(path,start,end,width):
    v=streaminfo(path)['streams'][0]
    want={'width':width,'height':width*9//16,'pix_fmt':'yuv420p','codec_name':'h264','profile':'High',
          'sample_aspect_ratio':'1:1','field_order':'progressive','color_range':'tv',
          'color_space':'bt709','color_transfer':'bt709','color_primaries':'bt709',
          'r_frame_rate':'60/1','avg_frame_rate':'60/1','time_base':'1/60000',
          'nb_frames':str(end-start)}
    problems={k:[v.get(k),value] for k,value in want.items() if v.get(k)!=value}
    assert int(v['start_pts'])==0 and int(v['duration_ts'])==(end-start)*1000,(path,v)
    assert 'extradata_hash' in v and not problems,(path,problems)
    return {k:v[k] for k in ('width','height','profile','level','time_base','extradata_hash','nb_frames','duration_ts','bit_rate')}
def source_id(segment,video_args,public):
    start,end,label=segment
    common=['inkline.py','blocking.py','projection.py','signature.py','private/inter.ttf','private/mono.ttf']
    sources=set(common)
    def include(names):
        for s in names.split():sources.add(s)
    if start<1608:
        include('desktop.py revision.py siding.py trial.py opener.py express.py bay.py private/current10.png demo/route.js demo/route.test.js')
    if end>1575 and start<2089:include('voyage.py harbor.py harbor_mesh.py bay.py')
    if end>2036 and start<2260:include('dusk.py harbor.py harbor_mesh.py voyage.py bay.py express.py')
    if end>2218:include('terminus.py opener.py express.py')
    art=P.parent.parent/'film'/'assets'/'codex.png'
    records={s:file_sha(P/s) for s in sorted(sources)}
    if end>2520 and not public:records['app-icon']=file_sha(art)
    meta=json.dumps(dict(public=public,clip=segment,options=video_args,files=records),sort_keys=True)
    return hashlib.sha256(meta.encode()).hexdigest()
def encode_args(start,end,width,quality):
    h=width*9//16
    preset,crf={'master':('fast','15.4'),'detail':('fast','16.2'),'preview':('veryfast','17.1')}[quality]
    # The compressed holding card has its own IDR, so every still frame sees the same source.
    points=[f for f in (0,351,567,729,789,852,933,1097,1342,1530,1576,1665,2038,2088,2238,2341,2520,2592) if start<f<end]
    keys=['-force_key_frames',','.join(f'{(f-start)/60:.9f}' for f in points)] if points else []
    return ['-f','rawvideo','-pix_fmt','bgra','-s:v',f'{width}x{h}','-framerate','60','-i','pipe:0',
            '-map','0:v:0','-an','-sn','-dn','-map_metadata','-1',
            '-vf','scale=in_range=full:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int,format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709',
            '-c:v','libx264','-preset',preset,'-crf',crf,'-profile:v','high','-level:v','4.2',
            '-pix_fmt','yuv420p','-fps_mode','passthrough','-color_range','tv',
            '-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709',
            '-x264-params','keyint=120:min-keyint=1:scenecut=25:open-gop=0:force-cfr=1:lookahead-threads=1:colorprim=bt709:transfer=bt709:colormatrix=bt709',
            '-threads','2','-video_track_timescale','60000','-movflags','+faststart+write_colr']+keys
def check_tags(temp):
    # FFmpeg 8 can drop primaries or TRC when a RGB source has no frame tags.
    # Image samples were already matrix/range-converted by the scale filter.
    info=streaminfo(temp)['streams'][0]
    if info.get('color_transfer')=='bt709' and info.get('color_primaries')=='bt709':return
    assert info.get('color_space')=='bt709' and info.get('color_range')=='tv',info
    output=temp.with_name(temp.stem+'-tagged.mp4')
    params=['-i',str(temp),'-map','0:v:0','-an','-map_metadata','-1','-c:v','copy',
            '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
            '-colorspace','bt709','-color_range','tv','-color_trc','bt709','-color_primaries','bt709',
            '-movflags','+faststart+write_colr','-video_track_timescale','60000',str(output)]
    run(work(params))
    result=streaminfo(output)['streams'][0]
    assert result.get('color_transfer')=='bt709' and result.get('color_primaries')=='bt709',result
    output.replace(temp)
def encode(segment,width,quality,public=False,reuse=True):
    start,end,label=segment
    RUN.mkdir(exist_ok=True)
    out=RUN/f'{quality}-{width}-{label}.mp4'
    proof=out.with_suffix('.json')
    options=encode_args(start,end,width,quality)
    fingerprint=source_id(segment,options,public)
    if reuse and out.is_file() and proof.is_file():
        last=json.loads(proof.read_text(encoding='utf-8'))
        if last.get('input')==fingerprint and last.get('sha256')==file_sha(out):
            validate_image(out,start,end,width)
            print('Reuse',out.name,flush=True)
            return out
    guard.budget(P,10)
    print('Evaluating',label,start,end,'at',width,quality,'frames/s',FPS,guard.report(P),flush=True)
    temp=out.with_name(out.stem+'-building.mp4')
    log=out.with_suffix('.log')
    begin=time.perf_counter();chunk=begin
    with log.open('wb') as err, Projector(width,quality) as drawing:
        cmd=work(options+[str(temp)])
        process=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=err,
                                  env=ENV,bufsize=2**20)
        try:
            for f in range(start,end):
                if (f-start)%60==0:
                    guard.budget(P,10)
                    now=time.perf_counter()
                    if f>start:
                        print(label,f,f'{60/(now-chunk):.1f} fps',guard.report(P) if (f-start)%240==0 else '',flush=True)
                    chunk=now
                v=drawing.expose(f,public)
                n=process.stdin.write(memoryview(v).cast('B'))
                assert n==v.nbytes
            process.stdin.close()
            ret=process.wait(timeout=120)
            if ret:raise RuntimeError(f'Encoding {label} failed, see {log.name}.')
        except BaseException:
            if process.poll() is None:process.terminate()
            try:process.wait(timeout=15)
            except Exception:pass
            err.flush()
            print(log.read_text(encoding='utf-8',errors='replace')[-1900:],flush=True)
            raise
    seconds=time.perf_counter()-begin
    check_tags(temp)
    desc=validate_image(temp,start,end,width)
    temp.replace(out)
    receipt=dict(clip=segment,picture=desc,bytes=out.stat().st_size,seconds=round(seconds,2),
                 counters=drawing.counts,input=fingerprint,sha256=file_sha(out))
    write_json(proof,receipt)
    print('Ready',out.name,desc['nb_frames'],'frames',receipt['bytes'],'bytes',f'{seconds:.1f} seconds',flush=True)
    return out

def timeline(paths,name):
    info=[streaminfo(path)['streams'][0] for path in paths]
    unique={p['extradata_hash'] for p in info}
    assert len(unique)==1,[(p['profile'],p['level'],p['extradata_hash']) for p in info]
    plan=RUN/(name+'.ffconcat')
    lines=['ffconcat version 1.0']
    for path,s in zip(paths,info):
        assert path.parent==RUN and s['time_base']=='1/60000'
        duration=int(s['duration_ts'])/60000
        assert abs(1.e6*duration-round(1.e6*duration))<1e-4 or len(paths)==1
        lines+=["file '"+path.name+"'",f'duration {duration:.9f}']
    plan.write_text('\n'.join(lines)+'\n',encoding='utf-8')
    return plan
def picture_with_sound(files,path,track=MIXFILE,credits='',title=TITLE):
    name=path.stem
    plan=timeline(files,name)
    temp=path.with_name(path.stem+'-building.mp4')
    guard.budget(P,10)
    expected=sum(int(streaminfo(x)['streams'][0]['nb_frames']) for x in files)
    wave=sf.info(str(track))
    assert wave.samplerate==48000 and wave.channels==2 and wave.frames==SPF*expected,(wave,expected)
    params=['-f','concat','-safe','1','-auto_convert','0','-i',str(plan),'-i',str(track),
            '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
            '-c:v','copy','-video_track_timescale','60000','-colorspace','bt709','-color_trc','bt709',
            '-color_primaries','bt709','-color_range','tv','-c:a','aac','-b:a','256k',
            '-ar','48000','-ac','2','-threads:a','1','-metadata','title='+title,
            '-metadata','description='+SOLO,'-metadata','comment='+credits.strip(),
            '-movflags','+faststart+write_colr',str(temp)]
    run(work(params))
    info=streaminfo(temp)
    v,a=info['streams']
    validate_image(temp,0,expected,v['width'])
    assert int(a['sample_rate'])==HZ and int(a['channels'])==2 and a['codec_name']=='aac'
    assert int(a['start_pts'])==0 and abs(float(a['duration'])-expected/FPS)<.001
    assert abs(float(info['format']['duration'])-expected/FPS)<.001
    temp.replace(path)
    print('Joined',path.name,len(files),'chapters',v['nb_frames'],'frames',path.stat().st_size,'bytes',flush=True)
    return path

def crop_sound(start,end,name):
    x,hz=sf.read(str(MIXFILE),start=start*SPF,stop=end*SPF,dtype='float32')
    assert hz==HZ
    out=OUT/(name+'.wav')
    x=fadex(x,.021,.107)
    sf.write(str(out),x,HZ,subtype='PCM_24')
    return out
def challenge(reuse):
    f0,f1,name=PROOF
    picture=encode(PROOF,1280,'detail',reuse=reuse)
    wav=crop_sound(f0,f1,'scored-change')
    picture_with_sound([picture],OUT/'scored-change.mp4',wav,
                       title='Next Stop, Harbor | test sequence')
    return picture,wav
def preview(reuse):
    source=encode((0,TOTAL,'preview'),960,'preview',reuse=reuse)
    picture_with_sound([source],OUT/'preview.mp4',title='Next Stop, Harbor | reduced proof')
def conformation(reuse):
    shared=[encode(s,1920,'master',reuse=reuse) for s in CHAPTERS]
    private=encode(TAILS['local'],1920,'master',reuse=reuse)
    public=encode(TAILS['public'],1920,'master',public=True,reuse=reuse)
    for variant,tail,stem,credit in [('private',private,'final','public'),('public',public,'public-share','public-share')]:
        copy=(P/(credit+'.txt')).read_text(encoding='utf-8')
        assert copy and 'OpenAI' in copy and 'Soularflair' in copy
        picture_with_sound(shared+[tail],P/(stem+'.mp4'),credits=copy,title=TITLE)
def entry():
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['sequence','preview','review','native'])
    parser.add_argument('--fresh',action='store_true')
    arg=parser.parse_args()
    reuse=not arg.fresh
    if arg.stage in ('sequence','review'):challenge(reuse)
    if arg.stage in ('preview','review'):preview(reuse)
    if arg.stage=='native':conformation(reuse)
if __name__=='__main__':entry()

