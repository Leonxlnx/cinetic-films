"""Resumable picture encoding and sample-continuous final mux.

Each piece begins on a video frame with an integer millisecond timestamp.
This keeps the MP4 concat demuxer on the exact CFR grid. Absolute scene times
drive every piece. The one continuous AAC encode happens during assembly.
"""
from pathlib import Path
import sys,hashlib,subprocess as sp,json,argparse,time,re,os
from clockwork import *

ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()

# Near shot boundaries. Intermediate cuts fall on whole milliseconds.
CUTS=(0,120,420,702,1056,1260,1521,1992,2283,2577,FRAMES)
PARAM=dict(width=1920,quality=1,fps=60,crf=14,samples=0,preset='fast')
PICTURE=('paths','clockwork','sync','paper','geometry','cinema','instrument','iron','take',
         'switches','resonator','finale','carrier','identity','resolve','typekit','editor',
         'rhythms','repetitions','sequencer','cut','render')
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def score_signature():
    # Physical and musical events share one clock. A stale backing render
    # should never accompany a newly edited pattern by accident.
    sources=('clockwork.py','sync.py','mix.py','chorus.py','materials.json')
    return hashlib.sha256(''.join(sha(ROOT/name) for name in sources).encode()).hexdigest()
def checked_score():
    file=ROOT/'cache'/'score.wav'
    meta=ROOT/'cues.json'
    if not file.is_file() or not meta.is_file():
        raise FileNotFoundError('Run mix.py and timings.py to build the soundtrack and cue list.')
    receipt=json.loads(meta.read_text(encoding='utf8'))
    if receipt.get('score_signature')!=score_signature() or receipt.get('pcm_sha256')!=sha(file):
        raise ValueError('The score or pattern changed. Run mix.py and timings.py before assembly.')
    return file
def local_score(path,count):
    # A separate cleared soundtrack is enough for a picture-only rebuild.
    # Preserve the user's unedited source and make a separate mux receipt.
    import soundfile as sf
    path=Path(path).resolve()
    if not path.is_file() or path.suffix.lower()!='.wav':
        raise ValueError('Provide an existing local WAV file.')
    info=sf.info(path)
    if info.samplerate!=48000 or info.channels!=2 or info.frames<count*800:
        raise ValueError(f'Provide at least {count*800} frames of 48 kHz stereo WAV audio.')
    return path

# The two editor-only ranges never pass through an OpenGL lens or lighting
# shader. They can be reused after a change to the physical model.
EDITOR=('paths','clockwork','sync','paper','typekit','editor','rhythms','repetitions',
        'sequencer','cut','render')
def uses_editor_only(piece):
    if piece is None:return False
    a,d=bounds(piece)
    return any(a>=lo and d<=hi for lo,hi in ((120,702),(1056,1521)))
def signature(piece=None):
    flat=uses_editor_only(piece)
    names=[ROOT/(name+'.py') for name in (EDITOR if flat else PICTURE)]
    if not flat:names+=sorted((ROOT/'source').glob('*'))
    names+=[ROOT.parent/'ink.py',ROOT.parent/'assets'/'Text.ttf',ROOT.parent/'assets'/'Semibold.ttf']
    names+=[ROOT/'refs'/'mark.svg']
    names+=[ROOT/'assets'/f'Jost{k}.ttf' for k in (500,620,740)]
    data=[(str(p.relative_to(ROOT.parent)).replace('\\','/'),sha(p)) for p in names if p.is_file()]
    data+=[CUTS,PARAM]
    return hashlib.sha256(json.dumps(data,sort_keys=True).encode()).hexdigest()
def probe(path):
    fields=('codec_name,codec_type,width,height,avg_frame_rate,start_time,duration,duration_ts,time_base,sample_rate,channels,pix_fmt,'
            'field_order,sample_aspect_ratio,color_space,color_transfer,color_primaries,color_range,nb_frames')
    cmd=['ffprobe','-v','error','-show_entries','stream='+fields,'-of','json',str(path)]
    return json.loads(sp.check_output(cmd))['streams']
def check_video(path,count,width=1920,final=False):
    data=probe(path)
    for stream in data:
        if stream.get('codec_type') in ('video','audio'):
            if abs(float(stream.get('start_time','1')))>.00001:
                raise ValueError(f'{path} has a nonzero stream start')
    video=next(d for d in data if d['codec_type']=='video')
    expect=dict(codec_name='h264',avg_frame_rate='60/1',pix_fmt='yuv420p',color_space='bt709',
                field_order='progressive',sample_aspect_ratio='1:1',color_transfer='bt709',
                color_primaries='bt709',color_range='tv',nb_frames=str(count),width=width,height=width*9//16)
    for k,target in expect.items():
        if video.get(k)!=target:raise ValueError(f'{path} {k} was {video.get(k)} and should be {target}')
    if abs(float(video['duration'])-count/FPS)>.0009:raise ValueError('Picture duration mismatch')
    sounds=[d for d in data if d['codec_type']=='audio']
    if final:
        if len(sounds)!=1:raise ValueError('Expected one sound stream')
        audio=sounds[0]
        if audio.get('codec_name')!='aac' or audio.get('channels')!=2 or audio.get('sample_rate')!='48000':raise ValueError('Sound format mismatch')
        if abs(float(audio['duration'])-count/FPS)>.0011:raise ValueError('Sound duration mismatch')
    elif sounds:raise ValueError('Source picture piece has unexpected audio')
    return data
def names(folder,i):
    return folder/f'part{i:02}.mp4',folder/f'part{i:02}.json'
def bounds(i):
    if i<1 or i>=len(CUTS):raise ValueError(f'Select a piece numbered 1 to {len(CUTS)-1}')
    return CUTS[i-1],CUTS[i]
def checked_piece(folder,i,stamp):
    path,receipt=names(folder,i)
    a,d=bounds(i)
    if not path.is_file() or not receipt.is_file():raise ValueError(f'Missing piece {i}')
    rec=json.loads(receipt.read_text(encoding='utf8'))
    if rec['signature']!=stamp or rec['frames']!=[a,d] or rec['sha256']!=sha(path):
        raise ValueError(f'Piece {i} has a different picture recipe. Rebuild that piece.')
    check_video(path,d-a,PARAM['width'])
    return rec
def render_one(folder,i,force=False):
    a,d=bounds(i);stamp=signature(i)
    path,receipt=names(folder,i)
    if not force and path.is_file() and receipt.is_file():
        checked_piece(folder,i,stamp)
        print(f'Piece {i} already verified.');return
    import render as r
    if uses_editor_only(i) and not any(r.threed(f/(T*FPS)) for f in range(a,d)):
        from paper import Paper
        s=Paper(PARAM['width'])
        print('Rendering only the vector stage',flush=True)
    else:
        s=r.Studio(PARAM['width'],PARAM['quality'])
        r.prepare_stage(s);r.prepare_resonator(s)
    tmp=folder/f'part{i:02}.pending.mp4'
    t0=time.monotonic()
    r.film(s,tmp,a,d,PARAM['fps'],PARAM['crf'],PARAM['samples'],True,PARAM['preset'])
    elapsed=time.monotonic()-t0
    check_video(tmp,d-a,PARAM['width'])
    if signature(i)!=stamp:raise RuntimeError('Picture recipe changed during rendering')
    rec=dict(piece=i,frames=[a,d],signature=stamp,settings=PARAM,elapsed=round(elapsed,2),sha256=sha(tmp))
    tmp.replace(path)
    receipt.write_text(json.dumps(rec,indent=2),encoding='utf8')
    print(f'Verified {d-a} frames in {elapsed:.1f} seconds.')
def verify_pts(path,total):
    raw=sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts_time','-of','csv=p=0',str(path)])
    pts=sorted(float(x) for x in raw.decode().strip().splitlines() if x.strip())
    if len(pts)!=total:raise ValueError(f'{len(pts)} packets for {total} frames')
    error=max(abs(t-i/FPS) for i,t in enumerate(pts))
    if error>1.e-6:raise ValueError(f'Nonuniform timestamps, worst offset {error:.8f}s')
    return error
def mux(folder,parts,sound,target,count=FRAMES,width=1920):
    for p in parts:
        if p.parent!=folder or not re.fullmatch(r'part[0-9]+\.mp4',p.name):raise ValueError('Unexpected segment path')
    playlist=folder/'picture.ffconcat'
    playlist.write_text('ffconcat version 1.0\n'+''.join(f"file '{p.name}'\n" for p in parts),encoding='ascii')
    tmp=folder/'mux.pending.mp4'
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','2','-f','concat','-safe','1','-i',str(playlist),
         '-i',str(sound),'-map','0:v:0','-map','1:a:0','-c:v','copy','-video_track_timescale','60000',
         '-c:a','aac','-b:a','320k','-ar','48000','-ac','2','-t',f'{count/FPS:.8f}','-movflags','+faststart',str(tmp)]
    sp.run(cmd,check=True)
    check_video(tmp,count,width,True)
    err=verify_pts(tmp,count)
    tmp.replace(target)
    return err
def assemble(folder,target,existing_score=None):
    stamp=signature()
    items=[checked_piece(folder,i,signature(i)) for i in range(1,len(CUTS))]
    wav=checked_score() if existing_score is None else local_score(existing_score,CUTS[-1])
    recipe=sha(ROOT/'cues.json') if existing_score is None else None
    error=mux(folder,[names(folder,i)[0] for i in range(1,len(CUTS))],wav,target,CUTS[-1],PARAM['width'])
    receipt=dict(signature=stamp,pieces=items,score=sha(wav),recipe=recipe,mux_code=sha(__file__),
                 file=target.name,sha256=sha(target),maximum_pts_error_s=error,streams=probe(target))
    name='mux.json' if recipe else target.stem+'.mux.json'
    (folder/name).write_text(json.dumps(receipt,indent=2),encoding='utf8')
    print('Verified',target)
def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--version',default='master')
    mode=arg.add_mutually_exclusive_group(required=True)
    mode.add_argument('--part',type=int)
    mode.add_argument('--assemble',action='store_true')
    mode.add_argument('--list',action='store_true')
    arg.add_argument('--force',action='store_true',help='Replace an older render of the selected part')
    arg.add_argument('--output',default='final.mp4')
    arg.add_argument('--local-score',type=Path,help='Use a cleared WAV in place of the local source mix. Relative paths start in this project.')
    args=arg.parse_args()
    if args.local_score and not args.assemble:arg.error('--local-score applies only to --assemble')
    if not re.fullmatch('[a-zA-Z0-9_-]+',args.version):arg.error('Use a short version identifier')
    folder=ROOT/'cache'/args.version
    target=(ROOT/args.output).resolve()
    if not target.is_relative_to(ROOT) or target.suffix.lower()!='.mp4':arg.error('Use a project-local MP4 path')
    guard.budget(ROOT)
    if args.list:
        stamp=signature();print('Picture signature',stamp)
        for i in range(1,len(CUTS)):
            try:checked_piece(folder,i,signature(i));status='ready'
            except ValueError as e:status=str(e)
            a,d=bounds(i)
            print(f'{i}    {a:4d}-{d-1:4d}   {(d-a)/FPS:5.2f} s   {status}')
        return
    folder.mkdir(exist_ok=True,parents=True)
    if args.assemble:assemble(folder,target,ROOT/args.local_score if args.local_score else None)
    else:render_one(folder,args.part,args.force)
if __name__=='__main__':main()

