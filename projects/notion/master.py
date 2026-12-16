"""Render short groups of resumable chapters through the workspace's common queue.

Start this script directly from the workspace. Each turn releases the queue
after at most three chapters. Only matching source checksums can be joined.
"""
from pathlib import Path
import argparse, hashlib, json, os, subprocess as sp, sys, wave, re, time, uuid
from fractions import Fraction
HERE=Path(__file__).resolve().parent
PROJECTS=HERE.parent
ROOT=PROJECTS.parent
sys.path.insert(0,str(PROJECTS))
import guard
guard.gentle()
FPS=60
N=2850
RATE=48000
NAME='notion'

def boundary(beat):
    from math import ceil
    return ceil((.14+beat*60./105)*FPS)
TAKES=[0,*map(boundary,(16.,25.5,38.,46.,52.,60.,69.)),N]
CHAPTERS=('plans','day','drag','time','book','run','kite','stub')
SOURCES=('press.py','brush.py','book.py','calendar_ui.py','cut.py','desk.py','finale.py',
         'kite.py','meadow.py','plates.py','render.py','signoff.py','taro.py','theatre.py','master.py')
PYTHON=sys.executable

def queued(script,*args):
    command=[PYTHON,str(PROJECTS/'queue_run.py'),NAME,'--',PYTHON,'-X','utf8',str(HERE/script),*map(str,args)]
    sp.run(command,check=True,cwd=ROOT)
def hash_file(path):
    d=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''):
            d.update(block)
    return d.hexdigest()
def signature(args):
    h=hashlib.sha256()
    files=[HERE/name for name in SOURCES]+[PROJECTS/'ink.py']
    entries=json.loads((HERE/'manifest.json').read_text('utf8'))['inputs']
    art={n:r['sha256'] for n,r in entries.items() if not n.startswith('audio/')}
    h.update(json.dumps(art,sort_keys=True).encode('utf8'))
    files+=list((HERE/'type').glob('*.ttf'))
    files+=[PROJECTS/'assets'/f'{k}.ttf' for k in ('Strong','Book','Text','Heavy')]
    for file in sorted(files):
        h.update(file.name.encode())
        h.update(hash_file(file).encode())
    h.update(str((FPS,TAKES,args.width,args.crf,args.samples,not args.draft)).encode())
    return h.hexdigest()
def probe(path,*opts):
    return json.loads(sp.check_output(['ffprobe','-v','error','-of','json',*opts,str(path)]))
def inspect(path,width,frames,with_audio=False):
    data=probe(path,'-show_streams')
    videos=[s for s in data['streams'] if s['codec_type']=='video']
    audios=[s for s in data['streams'] if s['codec_type']=='audio']
    if len(videos)!=1 or len(audios)!=int(with_audio):
        raise ValueError(f'Unexpected streams in {path.name}.')
    video=videos[0]
    required=dict(codec_name='h264',pix_fmt='yuv420p',color_space='bt709',color_range='tv',
        sample_aspect_ratio='1:1',field_order='progressive',color_transfer='bt709',color_primaries='bt709',width=width,height=width*9//16,nb_frames=str(frames))
    differences={k:(v,video.get(k)) for k,v in required.items() if video.get(k)!=v}
    if differences or Fraction(video['avg_frame_rate'])!=FPS:
        raise ValueError(f'Picture mismatch for {path.name} {differences}')
    if abs(float(video['start_time']))>1e-5:raise ValueError('Picture starts late.')
    if with_audio:
        audio=audios[0]
        if abs(float(audio['start_time']))>1e-5:raise ValueError('Score starts late.')
        if (audio.get('codec_name'),int(audio['sample_rate']),audio['channels'])!=('aac',RATE,2):
            raise ValueError('Audio must be AAC, 48 kHz, stereo.')
        if abs(float(audio['duration'])-N/FPS)>1/FPS:
            raise ValueError('Audio duration is incorrect.')
        points=probe(path,'-select_streams','v:0','-show_entries','packet=pts,duration','-show_packets')['packets']
        period=1/Fraction(video['time_base'])/FPS
        if len(points)!=frames:raise ValueError('Unexpected packet count.')
        for i,p in enumerate(sorted(points,key=lambda x:int(x['pts']))):
            if int(p['pts'])!=i*period or int(p['duration'])!=period:
                raise ValueError(f'Irregular presentation time at frame {i}.')
    return video
def verify_wav(path):
    """The mux accepts local stereo PCM without collecting or altering it."""
    try:
        with wave.open(str(path),'rb') as f:
            if (f.getframerate(),f.getnchannels(),f.getnframes())!=(RATE,2,RATE*N//FPS):
                raise ValueError('The score must be exactly 47.5 seconds of stereo 48 kHz PCM WAV.')
    except (OSError,wave.Error,EOFError) as error:
        raise ValueError(f'Cannot read the local PCM WAV. {error}') from error
    return hash_file(path)

def join(args,files,directory,movie,score):
    guard.budget(HERE)
    digest=verify_wav(score)
    origin={'local_score_sha256':digest} if args.score else score_inputs()
    manifest=directory/'cut.ffconcat'
    lines=['ffconcat version 1.0']
    for i,item in enumerate(files):
        inspect(item,args.width,TAKES[i+1]-TAKES[i])
        lines.extend([f'file {item.name}',f'duration {(TAKES[i+1]-TAKES[i])/FPS:.10f}'])
    manifest.write_text('\n'.join(lines)+'\n','ascii')
    movie.parent.mkdir(parents=True,exist_ok=True)
    tmp=directory/'check.mp4'
    sp.run(['ffmpeg','-loglevel','error','-y','-filter_threads','2','-f','concat','-safe','1','-i',str(manifest),
        '-i',str(score),'-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-b:a','256k','-ar',str(RATE),
        '-threads','2','-metadata','title=Windy! · Notion Calendar','-movflags','+faststart',str(tmp)],check=True)
    video=inspect(tmp,args.width,N,True)
    if hash_file(score)!=digest:raise ValueError('The local soundtrack changed during assembly.')
    os.replace(tmp,movie)
    poster_frame=round((.14+49.36*60/105)*FPS)
    # Seek inside the preceding frame. Any positive overstep lands one frame late.
    stamp=(poster_frame-.1)/FPS
    poster=HERE/'poster.jpg' if args.variant=='master' else movie.with_suffix('.jpg')
    sp.run(['ffmpeg','-loglevel','error','-y','-ss',str(stamp),'-threads','2','-i',str(movie),
        '-filter_threads','2','-vf','scale=in_color_matrix=bt709:out_color_matrix=bt601:out_range=full,format=yuvj444p',
        '-q:v','1','-frames:v','1','-threads','1',str(poster)],check=True)
    receipt=dict(file=movie.name,sha256=hash_file(movie),poster_frame=poster_frame,
                 poster_sha256=hash_file(poster),code=signature(args),score=digest,
                 sources=origin,clips={item.name:hash_file(item) for item in files},
                 boundaries=TAKES,video=video)
    (directory/'result.json').write_text(json.dumps(receipt,indent=2),'utf8')
    print(f'Verified {movie} with {N} continuous frames and stereo sound.',flush=True)

def score_inputs():
    return {name:hash_file(HERE/name) for name in ('score.py','manifest.json','cues.json','out/mix.wav')}

def current_score():
    try:
        return json.loads((HERE/'out'/'score.json').read_text('utf8'))==score_inputs()
    except (OSError,ValueError):
        return False

def confirm(clip,key,index,turn=None):
    if not clip.is_file() or not clip.with_suffix('.json').is_file():return False
    try:
        info=json.loads(clip.with_suffix('.json').read_text('utf8'))
        return (info['code']==key and (not turn or info['turn']==turn)
                and info['range']==TAKES[index:index+2] and hash_file(clip)==info['sha256'])
    except (OSError,ValueError,KeyError):
        return False

# Seconds measured on the production machine, used only to release the queue
# before another chapter would take the turn beyond the working allowance.
ESTIMATE=dict(plans=318,day=143,drag=245,time=228,book=331,run=163,kite=204,stub=238)
def render_turn(args,key,files):
    expected,turn,indices=args.batch
    ids=[int(part) for part in indices.split(',')]
    if (expected!=key or len(ids)>3 or any(not 0<=i<len(files) for i in ids)):
        raise SystemExit('Revision mismatch or invalid batch.')
    started=time.monotonic()
    weight=0.
    for i in ids:
        clip=files[i]
        name=CHAPTERS[i]
        start,end=TAKES[i:i+2]
        lap=time.monotonic()
        elapsed=lap-started
        estimate=ESTIMATE.get(name,450)
        if weight and elapsed+estimate*max(1.,elapsed/weight)>22*60:
            print('Releasing the queue before the next chapter.',flush=True)
            break
        if signature(args)!=key:raise SystemExit('The visual sources changed. Rerun for the new revision.')
        tmp=clip.with_suffix('.partial.mp4')
        print(f'{name} takes frames {start} through {end-1}',flush=True)
        cmd=['--width',args.width,'--fps',FPS,'--start',start/FPS,'--end',end/FPS,'--crf',args.crf,'--samples',args.samples,'--out',tmp.relative_to(HERE)]
        if not args.draft:cmd+=['--high']
        sp.run([PYTHON,'-X','utf8',str(HERE/'render.py'),*map(str,cmd)],cwd=ROOT,check=True)
        inspect(tmp,args.width,end-start)
        if signature(args)!=key:raise SystemExit('The visual sources changed. Rerun for the new revision.')
        duration=round(time.monotonic()-lap,2)
        receipt=dict(file=clip.name,range=[start,end],code=key,sha256=hash_file(tmp),turn=turn,seconds=duration)
        note=clip.with_suffix('.partial.json')
        note.write_text(json.dumps(receipt,indent=2),'utf8')
        os.replace(tmp,clip)
        os.replace(note,clip.with_suffix('.json'))
        weight+=estimate
        print(f'{name} verified in {duration:.1f} seconds at {(end-start)/max(duration,.01):.2f} fps',flush=True)

def schedule(args,key,files):
    pending=[]
    for i,clip in enumerate(files):
        if args.only and CHAPTERS[i] not in args.only:continue
        if not args.fresh and confirm(clip,key,i):
            inspect(clip,args.width,TAKES[i+1]-TAKES[i])
            print(f'Reusing {clip.name}',flush=True)
        else:
            pending.append(i)
    group=1 if args.two_reels else args.per_turn
    while pending:
        ids=pending[:group]
        turn=uuid.uuid4().hex[:12]
        options=['--variant',args.variant,'--width',args.width,'--samples',args.samples,'--crf',args.crf]
        if args.draft:options+=['--draft']
        if args.two_reels:options+=['--two-reels']
        queued('master.py',*options,'--batch',key,turn,','.join(map(str,ids)))
        rendered=[i for i in ids if confirm(files[i],key,i,turn)]
        if not rendered:raise SystemExit('No matching chapter was produced. Check the batch receipts.')
        pending=[i for i in pending if i not in rendered]

def main():
    global CHAPTERS
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--variant',default='master',help='Use a separate name for reduced-size proofs.')
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--samples',type=int,default=0,help='Zero selects the shot-specific shutter.')
    parser.add_argument('--draft',action='store_true',help='Use the fast, lower-resolution shadow pass.')
    parser.add_argument('--crf',type=int,default=14)
    parser.add_argument('--only',nargs='+',choices=CHAPTERS,help='Render only selected batches. Join separately.')
    parser.add_argument('--join',action='store_true',help='Only join existing pictorial batches.')
    parser.add_argument('--fresh',action='store_true',help='Replace existing matching batches.')
    sound=parser.add_mutually_exclusive_group()
    sound.add_argument('--mix',action='store_true',help='Rebuild the original score using the verified local recordings.')
    sound.add_argument('--score',type=Path,help='Local 47.5 second, 48 kHz stereo PCM WAV to use for this build.')
    parser.add_argument('--two-reels',action='store_true',help='Group a light draft into two separately queued reels.')
    parser.add_argument('--per-turn',type=int,choices=(1,2,3),default=3,help='Maximum chapters per queue turn.')
    parser.add_argument('--batch',nargs=3,help=argparse.SUPPRESS)
    args=parser.parse_args()
    if not re.fullmatch('[a-zA-Z0-9_-]+',args.variant):parser.error('Invalid variant name.')
    if args.variant=='master' and (args.draft or args.width!=1920):
        parser.error('Choose another variant name for a proof.')
    if args.width%32 or args.width<320 or args.width>1920:parser.error('Choose a multiple of 32 between 320 and 1920.')
    if args.samples not in (0,1,2,3,4,5,6,8):parser.error('Choose 0 through 6, or 8 samples.')
    if args.join and args.only:parser.error('Use --join separately.')
    if args.two_reels:
        if not args.draft or args.width>960 or args.only or args.samples not in (1,2):
            parser.error('Use --two-reels for complete drafts up to 960 wide at one or two samples.')
        CHAPTERS=('desk','field')
        TAKES[:]=[0,boundary(46.),N]
    if os.environ.get('CINETIC_JOB_CAPPED')=='yes' and not args.batch:
        parser.error('Start master.py directly. It schedules each render turn in the shared queue.')
    guard.budget(HERE)
    sp.run([PYTHON,str(HERE/'prepare.py')],check=True,cwd=ROOT)
    key=signature(args)
    directory=HERE/'out'/'batches'/f'{args.variant}-{key[:12]}'
    directory.mkdir(parents=True,exist_ok=True)
    files=[directory/f'{i+1:02d}-{name}.mp4' for i,name in enumerate(CHAPTERS)]
    if args.batch:
        render_turn(args,key,files)
        return
    score=args.score.resolve() if args.score else HERE/'out'/'mix.wav'
    if args.mix:
        sp.run([PYTHON,str(HERE/'prepare.py'),'--recordings'],check=True,cwd=ROOT)
        queued('score.py')
        if not current_score():raise SystemExit('The score or its receipts changed. Rebuild with --mix.')
    if args.score:
        try:initial_audio=verify_wav(score)
        except ValueError as exc:parser.error(str(exc))
    elif not args.only and not current_score():
        parser.error('Use --score with a cleared local WAV. The required length is 47.5 seconds.')
    if not args.join:schedule(args,key,files)
    if args.only:
        print(f'Batches in {directory}',flush=True)
    else:
        sound_ok=(verify_wav(score)==initial_audio) if args.score else current_score()
        if signature(args)!=key or not sound_ok:raise SystemExit('The revision changed. Run again.')
        for i,clip in enumerate(files):
            if not confirm(clip,key,i):raise SystemExit(f'Missing or changed batch {clip.name}. Run again without --join.')
        movie=(HERE/'final.mp4' if args.variant=='master' else HERE/'prev'/f'{args.variant}.mp4')
        join(args,files,directory,movie,score)
if __name__=='__main__':main()

