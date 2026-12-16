"""Resumable picture encoding and sample-continuous final mux.

Each piece begins on a video frame with an integer millisecond timestamp.
This keeps the MP4 concat demuxer on the exact CFR grid. Absolute scene times
drive every piece. The one continuous AAC encode happens during assembly.
"""
from pathlib import Path
import sys,hashlib,subprocess as sp,json,argparse,time,re,os
from paths import *
from camera import CUTS,PARAM
FRAMES=CUTS[-1]
PICTURE=('paths','camera','forms','mist','plates','stage','facets','concert','liquid','phone','readout',
         'artist','canal','find','home','jacket','journey','last','opening','premiere','pressing',
         'proof','rhythm','sequence','sleeve','wavefront')
def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda:f.read(2**20),b''):h.update(chunk)
    return h.hexdigest()
def recipe_digest(rows):
    return hashlib.sha256(json.dumps(rows,sort_keys=True).encode()).hexdigest()
def digest_files(files):
    return {str(p.relative_to(PROJECTS)).replace('\\','/'):sha(p) for p in sorted(set(files))}
def score_signature(ledger):
    sources=[ROOT/f'{s}.py' for s in ('paths','score','record','premiere','rhythm')]
    sources.append(A/'Cold Funk.mp3')
    for item in ledger:
        source=item['source']
        if not source.startswith('original synthesis '):
            if not re.fullmatch('[a-z_0-9]+',source):raise ValueError(source)
            sources.append(PROJECTS/'assets'/'kenney-interface'/(source+'.ogg'))
    return digest_files(sources)
def audio(folder):
    import record
    tmp=folder/'audio-take.wav'
    record.master(tmp,FRAMES,gain=6.9)
    ledger=json.loads(tmp.with_suffix('.json').read_text(encoding='utf8'))
    sources=score_signature(ledger)
    out=folder/'score.wav';tmp.replace(out)
    ledger=sorted(ledger,key=lambda item:item['sample'])
    for item in ledger:item['beat']=round(item['beat']+32.,5)
    (folder/'score.json').write_text(json.dumps(ledger,indent=2),encoding='utf8')
    record=dict(inputs=sources,score=sha(out),timings=sha(folder/'score.json'),gain_db=6.9)
    (folder/'mix.json').write_text(json.dumps(record,indent=2),encoding='utf8')
    print('Score',len(ledger),record['score'],flush=True)
def checked_score(folder):
    file=folder/'score.wav'
    index=folder/'score.json'
    mix=folder/'mix.json'
    if not all(p.is_file() for p in (file,index,mix)):raise ValueError('Run master.py --audio first.')
    memo=json.loads(mix.read_text(encoding='utf8'))
    log=json.loads(index.read_text(encoding='utf8'))
    if memo['inputs']!=score_signature(log) or memo['score']!=sha(file) or memo['timings']!=sha(index):
        raise ValueError('The score or event list changed. Rebuild the score with master.py --audio.')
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

def manifest():
    from plates import PLATES
    files=[ROOT/(name+'.py') for name in PICTURE]
    files+=list(S.glob('*'))
    files+=[PROJECTS/'assets'/(name+'.ttf') for name in ('Book','Text','Strong','Display','Heavy','Semibold')]
    files+=[A/f for f in ('Anton.ttf','Shrikhand.ttf','coast.mp4','kloppenheim_06_puresky.hdr')]
    files+=[C/'gatefold.npy',C/'mist.npy',C/'treeline'/'520.jpg']
    for name in ('spray','beam','sun','white'):
        source,first,last=PLATES[name]
        files+=[C/name/f'{i}.jpg' for i in range(first,last)]
    return dict(files=digest_files(files),cuts=list(CUTS),settings=PARAM)
def signature(piece=None):return recipe_digest(manifest())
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
    # The first three receipts predate inclusion of the separate curtain
    # choreography in the file list. Preserve the originals, and verify any
    # historical receipt against its original digest and a pre-render archive.
    if rec['signature']!=stamp:
        extension=folder/'first-pass-archive.json'
        memo=json.loads(extension.read_text(encoding='utf8')) if extension.is_file() else {}
        if (memo.get('current_recipe')!=stamp or memo.get('prior_recipe')!=rec['signature']
            or memo.get('receipts',{}).get(receipt.name)!=sha(receipt)
            or memo.get('curtain_sha256')!=sha(ROOT/'concert.py')):
            raise ValueError(f'Piece {i} has a different picture recipe. Rebuild that piece.')
        rec['archive_check']=sha(extension)
    if rec['frames']!=[a,d] or rec['sha256']!=sha(path):
        raise ValueError(f'Piece {i} does not match the recorded range or picture.')
    check_video(path,d-a,PARAM['width'])
    return rec
def render_batch(folder,indices,force=False):
    import camera
    recipe=manifest()
    stamp=recipe_digest(recipe)
    (folder/('inputs-'+stamp[:16]+'.json')).write_text(json.dumps(recipe,indent=2),encoding='utf8')
    studio=None
    for i in indices:
        a,d=bounds(i)
        path,receipt=names(folder,i)
        if not force and path.is_file() and receipt.is_file():
            checked_piece(folder,i,stamp)
            print(f'Piece {i} already verified.',flush=True)
            continue
        if signature()!=stamp:raise ValueError('Picture source changed since batch start.')
        if studio is None:studio=camera.Native(PARAM['width'])
        tmp=folder/f'part{i:02}.pending.mp4'
        stream=camera.encode(tmp,**PARAM)
        t0=time.monotonic()
        try:
            for f in range(a,d):
                guard.budget(ROOT,10)
                stream.stdin.write(studio.frame(f))
                if (f-a)%64==0:print(f'Piece {i} frame {f} of {d-1}, elapsed {time.monotonic()-t0:.1f} s',flush=True)
        finally:
            stream.stdin.close()
            if stream.wait():raise OSError(f'Encoder for piece {i}')
        elapsed=time.monotonic()-t0
        check_video(tmp,d-a,PARAM['width'])
        verify_pts(tmp,d-a)
        if signature()!=stamp:raise RuntimeError('Picture recipe changed during rendering')
        rec=dict(piece=i,frames=[a,d],signature=stamp,settings=PARAM,elapsed=round(elapsed,2),sha256=sha(tmp))
        tmp.replace(path)
        receipt.write_text(json.dumps(rec,indent=2),encoding='utf8')
        print(f'Verified piece {i}, {d-a} frames in {elapsed:.1f} seconds.',flush=True)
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
    tag='“Cold Funk” Kevin MacLeod (incompetech.com) · Licensed under Creative Commons: By Attribution 4.0 License http://creativecommons.org/licenses/by/4.0/ · Excerpt, perspective and ending edit'
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-y','-threads','2','-filter_threads','1','-f','concat','-safe','1','-i',str(playlist),
         '-i',str(sound),'-map','0:v:0','-map','1:a:0','-c:v','copy','-video_track_timescale','60000',
         '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
         '-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',
         '-af','volume=-0.5dB','-c:a','aac','-b:a','288k','-ar','48000','-ac','2','-t',f'{count/FPS:.8f}',
         '-metadata','title=A song slips away · Shazam | Independent motion study',
         '-metadata','comment='+tag,'-movflags','+faststart+write_colr',str(tmp)]
    sp.run(cmd,check=True)
    check_video(tmp,count,width,True)
    err=verify_pts(tmp,count)
    tmp.replace(target)
    return err
def assemble(folder,target,existing_score=None):
    stamp=signature()
    items=[checked_piece(folder,i,stamp) for i in range(1,len(CUTS))]
    wav=checked_score(folder) if existing_score is None else local_score(existing_score,CUTS[-1])
    recipe=sha(folder/'mix.json') if existing_score is None else None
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
    mode.add_argument('--part',type=int,nargs='+')
    mode.add_argument('--audio',action='store_true')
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
            try:checked_piece(folder,i,stamp);status='ready'
            except ValueError as e:status=str(e)
            a,d=bounds(i)
            print(f'{i}    {a:4d}-{d-1:4d}   {(d-a)/FPS:5.2f} s   {status}')
        return
    folder.mkdir(exist_ok=True,parents=True)
    if args.assemble:assemble(folder,target,ROOT/args.local_score if args.local_score else None)
    elif args.audio:audio(folder)
    else:render_batch(folder,args.part,args.force)
if __name__=='__main__':main()
