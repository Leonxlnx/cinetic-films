"""Resumable native master with exact shot dependencies and one AAC encode."""
import argparse,ast,hashlib,json,re,subprocess as sp,time
from pathlib import Path
from camera import PIECES,AVC,Native,encode
from space import *

TOTAL=PIECES[-1]
PANELS=range(1,len(PIECES))
# Only the stages sampled by a segment are included in its shader digest.
# Include a half-frame margin to protect time samples across the joins.
LOOKS=(
    (-1.,9.5,('face.glsl','inquiry.glsl','scan.frag')),
    (9.5,21.99,('inquiry.glsl','crease.glsl','blackfold.glsl','title.glsl','transition.frag')),
    (21.99,33.78,('title.glsl','triad.glsl','mapB.frag')),
    (33.78,43.5,('duet.glsl','response.frag')),
    (43.5,46.65,('fill.glsl','wind.frag')),
    (46.65,54.2,('face.glsl','fill.glsl','union.frag')),
    (54.2,100.,('face.glsl','close.frag')),
)
DECLARED={'burn.frag','color.glsl'}|{name for l,r,files in LOOKS for name in files}
def sha(p):
    h=hashlib.sha256()
    with Path(p).open('rb') as f:
        for buf in iter(lambda:f.read(2**20),b''):h.update(buf)
    return h.hexdigest()
def digest(value):return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode('utf-8')).hexdigest()
def write(path,value):
    q=path.with_suffix(path.suffix+'.tmp')
    q.write_text(json.dumps(value,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    q.replace(path)
def read(path):return json.loads(Path(path).read_text(encoding='utf-8'))
def inventory(files):return {p.relative_to(PROJECTS).as_posix():sha(p) for p in sorted(set(files))}
def python_inputs(entry):
    """Derive rather than hand-copy the transitive local import list."""
    seen=set()
    candidates={p.stem:p for p in ROOT.glob('*.py')}
    candidates.update(ink=PROJECTS/'ink.py')
    def inspect(name):
        p=candidates.get(name)
        if p is None or p in seen:return
        seen.add(p)
        tree=ast.parse(p.read_text(encoding='utf-8'))
        for part in ast.walk(tree):
            if isinstance(part,ast.ImportFrom):inspect(part.module)
            if isinstance(part,ast.Import):
                for module in part.names:inspect(module.name)
            if (entry=='camera' and isinstance(part,ast.Constant) and isinstance(part.value,str)
                and part.value.endswith(('.glsl','.frag','.vert')) and part.value not in DECLARED):
                raise ValueError(f'Update stage dependencies for {part.value}')
    inspect(entry)
    return seen
def bounds(piece):
    if piece not in PANELS:raise ValueError(f'Use a piece number from 1 to {len(PIECES)-1}.')
    return PIECES[piece-1],PIECES[piece]
def layer_files(l,r):
    names={'color.glsl','burn.frag'}
    for first,last,items in LOOKS:
        if beat(l-.5)<last and beat(r-.5)>first:names.update(items)
    return {S/f for f in names}
def picture_recipe(piece):
    l,r=bounds(piece)
    files=python_inputs('camera')|layer_files(l,r)
    files.add(ROOT/'refs/first-hero.png')
    files.update({A/'googlesans.ttf',A/'googlesansflex.ttf'})
    return dict(range=[l,r],settings=AVC,inputs=inventory(files))
def score_recipe():
    from duo import DEFAULT_EDIT,MASTER_GAIN
    import recorded
    files=(python_inputs('duo')|python_inputs('recorded')|recorded.FILES|{A/'ModernJazzSamba.mp3'})
    return dict(samples=TOTAL*800,rate=RATE,edit=DEFAULT_EDIT,gain_db=MASTER_GAIN,inputs=inventory(files))
def cue_audio(folder):
    from duo import mixdown,wavfile
    import recorded
    recipe=score_recipe()
    out,fx,music,ride,report=mixdown(recipe['samples'],recipe['edit'],recipe['gain_db'])
    out=out.astype('f',copy=False)
    report['recorded_effects']=recorded.apply(out,report['events'])
    if recipe!=score_recipe():raise ValueError('Sound inputs changed during mix')
    tmp=folder/'audio.pending.wav'
    wavfile.write(tmp,RATE,out.astype('f'))
    audio=folder/'score.wav'
    tmp.replace(audio)
    write(folder/'score.json',report)
    write(folder/'mix.json',dict(recipe=recipe,sha256=sha(audio),log=sha(folder/'score.json')))
    print('Sound',audio.name,sha(audio),len(report['events']),'principal accents',flush=True)
def checked_audio(folder):
    audio=folder/'score.wav'
    rec=read(folder/'mix.json')
    if rec['recipe']!=score_recipe() or rec['sha256']!=sha(audio) or rec['log']!=sha(folder/'score.json'):
        raise ValueError('Sound inputs changed. Run master.py --audio.')
    return audio
def external_audio(path):
    import soundfile as sf
    path=Path(path).resolve()
    info=sf.info(path)
    if path.suffix.lower()!='.wav' or info.channels!=2 or info.samplerate!=RATE or info.frames<TOTAL*800:
        raise ValueError('Use a cleared stereo 48 kHz WAV at least as long as the film.')
    return path
def streams(path):
    fields='codec_type,codec_name,avg_frame_rate,r_frame_rate,start_time,duration,duration_ts,time_base,nb_frames,width,height,pix_fmt,color_range,color_space,color_transfer,color_primaries,sample_aspect_ratio,field_order,channels,sample_rate'
    return json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream='+fields,'-of','json',str(path)]))['streams']
def check(path,n,complete=False,width=1920):
    data=streams(path)
    if len(data)!=(2 if complete else 1):raise ValueError('Unexpected streams')
    video=next(s for s in data if s['codec_type']=='video')
    expect=dict(codec_name='h264',avg_frame_rate='60/1',r_frame_rate='60/1',width=width,height=width*9//16,
        pix_fmt='yuv420p',color_range='tv',color_space='bt709',color_transfer='bt709',color_primaries='bt709',
        field_order='progressive',sample_aspect_ratio='1:1',nb_frames=str(n))
    for k,target in expect.items():
        if video.get(k)!=target:raise ValueError(f'{path} {k} = {video.get(k)!r}, expected {target!r}')
    for s in data:
        if abs(float(s['start_time']))>1e-6 or abs(float(s['duration'])-n/FPS)>.0011:
            raise ValueError(f'{path} stream bounds {s}')
    if complete:
        audio=next(s for s in data if s['codec_type']=='audio')
        if audio.get('codec_name')!='aac' or audio.get('channels')!=2 or audio.get('sample_rate')!='48000':
            raise ValueError('Unexpected audio format')
    result=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(path)])
    pts=sorted(float(i) for i in result.decode('ascii').strip().splitlines() if i.strip())
    if len(pts)!=n:raise ValueError('Wrong number of video packets')
    offset=max(abs(t-i/FPS) for i,t in enumerate(pts))
    if offset>1.e-6:raise ValueError(f'Worst time offset {offset:.8f}s')
    return dict(streams=data,max_pts_error_s=offset)
def piece_names(folder,i):return folder/f'part{i:02}.mp4',folder/f'part{i:02}.json'
def validate_piece(rec,i,checksum,current):
    if (not isinstance(rec,dict) or rec.get('piece')!=i or rec.get('sha256')!=checksum or
        rec.get('recipe')!=current or rec.get('signature')!=digest(current)):
        raise ValueError(f'Piece {i} was made from another recipe or changed. Rebuild the affected piece.')
def checked_piece(folder,i):
    l,r=bounds(i)
    path,receipt=piece_names(folder,i)
    if not path.is_file() or not receipt.is_file():raise ValueError(f'Missing piece {i}')
    rec=read(receipt)
    validate_piece(rec,i,sha(path),picture_recipe(i))
    check(path,r-l)
    return rec
def expose(folder,indices,force=False):
    stage=None
    for i in indices:
        l,r=bounds(i)
        path,receipt=piece_names(folder,i)
        if path.exists() and receipt.exists() and not force:
            checked_piece(folder,i)
            print('Already verified',i,flush=True)
            continue
        guard.budget(folder,10)
        before=picture_recipe(i)
        if stage is None:stage=Native()
        pending=folder/f'part{i:02}.pending.mp4'
        stream=encode(pending,**AVC)
        start=time.monotonic()
        try:
            for f in range(l,r):
                guard.budget(folder,10)
                stream.stdin.write(stage.frame(f))
                if (f-l)%60==0:print('Piece',i,f,'of',r-1,'seconds',round(time.monotonic()-start,1),flush=True)
        finally:
            stream.stdin.close()
            if stream.wait():raise OSError('Video encoder')
        elapsed=time.monotonic()-start
        details=check(pending,r-l)
        if before!=picture_recipe(i):raise ValueError(f'Inputs changed while exposing piece {i}')
        record=dict(piece=i,recipe=before,signature=digest(before),seconds=round(elapsed,3),sha256=sha(pending),**details)
        pending.replace(path);write(receipt,record)
        print('Verified',i,r-l,'frames in',round(elapsed,1),'seconds',flush=True)
def mux(folder,parts,sound,dest,n=TOTAL,width=1920,custom=False):
    for p in parts:
        if p.parent!=folder or not re.fullmatch(r'part[0-9]+\.mp4',p.name):raise ValueError('Unexpected piece path')
    playlist=folder/'picture.ffconcat'
    playlist.write_text('ffconcat version 1.0\n'+''.join(f"file '{p.name}'\n" for p in parts),encoding='ascii')
    tmp=folder/'mux.pending.mp4'
    tag=('Independent motion study. Replaced soundtrack.' if custom else
         '“Modern Jazz Samba” Kevin MacLeod (incompetech.com) · Licensed under Creative Commons: By Attribution 4.0 License https://creativecommons.org/licenses/by/4.0/ · Excerpt, timing and mix edit. Kenney, Interface Sounds 1.0, CC0 1.0. Tick 002 and Click 001 resampled, panned and layered.')
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','2','-filter_threads','1',
         '-f','concat','-safe','1','-i',str(playlist),'-i',str(sound),'-map','0:v:0','-map','1:a:0',
         '-c:v','copy','-video_track_timescale','60000',
         '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
         '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-c:a','aac','-b:a','272k','-ar','48000','-ac','2','-t',f'{n/FPS:.8f}',
         '-metadata','title=Where’s the yellow? · NotebookLM Mind Maps | April 2025 launch study',
         '-metadata','comment='+tag,'-movflags','+faststart+write_colr',str(tmp)]
    sp.run(cmd,check=True)
    stats=check(tmp,n,True,width)
    tmp.replace(dest)
    return stats
def assemble(folder,dest,replacement=None):
    if dest.exists():raise FileExistsError(f'Choose a new output name. {dest} already exists.')
    records=[checked_piece(folder,i) for i in PANELS]
    parts=[piece_names(folder,i)[0] for i in PANELS]
    score=external_audio(replacement) if replacement else checked_audio(folder)
    stats=mux(folder,parts,score,dest,custom=bool(replacement))
    proof=[dict(piece=r['piece'],signature=r['signature'],sha256=r['sha256']) for r in records]
    report=dict(file=dest.name,parts=proof,score=sha(score),custom=bool(replacement),
                assembly=sha(__file__),sha256=sha(dest),bytes=dest.stat().st_size,**stats)
    write(folder/(dest.stem+'.mux.json'),report)
    print('Master',dest,report['bytes'],report['sha256'],flush=True)
    return report
def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--version',default='master')
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--part',type=int,nargs='+')
    mode.add_argument('--audio',action='store_true')
    mode.add_argument('--list',action='store_true')
    mode.add_argument('--assemble',action='store_true')
    parser.add_argument('--force',action='store_true')
    parser.add_argument('--output',default='final.mp4')
    parser.add_argument('--local-score',type=Path)
    opt=parser.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',opt.version):parser.error('Use a short identifier')
    if opt.local_score and not opt.assemble:parser.error('Use --local-score with --assemble')
    dest=(ROOT/opt.output).resolve()
    if not dest.is_relative_to(ROOT) or dest.suffix.lower()!='.mp4':parser.error('Use a local MP4 path')
    folder=C/opt.version
    folder.mkdir(exist_ok=True,parents=True)
    guard.budget(folder,10)
    if opt.list:
        for i in PANELS:
            recipe=picture_recipe(i)
            try:checked_piece(folder,i);label='ready'
            except ValueError as err:label=str(err)
            l,r=bounds(i)
            print(f'{i}    {l:4d}-{r-1:4d}   {(r-l)/FPS:5.2f} s   {digest(recipe)[:16]}  {label}')
    elif opt.audio:cue_audio(folder)
    elif opt.part:expose(folder,opt.part,opt.force)
    else:assemble(folder,dest,ROOT/opt.local_score if opt.local_score else None)
if __name__=='__main__':main()

