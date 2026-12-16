"""Resume a film at its last whole frame, sharing one queued renderer in timed parts."""
from pathlib import Path
import sys, json, subprocess as sp
from argparse import ArgumentParser
import re, hashlib, shutil, uuid
ROOT=Path(__file__).resolve().parent
PROJECTS=ROOT.parent
WORKSPACE=PROJECTS.parent
sys.path.insert(0,str(PROJECTS))
import guard
guard.gentle()

def inspect(path,w,fps):
    streams=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(path)]))['streams']
    st=streams[0]
    if st['width']!=w or st['height']!=w*9//16 or st['r_frame_rate']!=str(fps)+'/1':
        raise ValueError(f'Unexpected dimensions or rate in {path.name}.')
    if w==1920 and fps==60:
        expected={'codec_name':'h264','sample_aspect_ratio':'1:1','field_order':'progressive',
                  'pix_fmt':'yuv420p','color_range':'tv','color_space':'bt709',
                  'color_transfer':'bt709','color_primaries':'bt709'}
        for key,value in expected.items():
            if st.get(key)!=value:raise ValueError(f'Unexpected {key} in {path.name}.')
    count=int(st['nb_frames'])
    if count<=0:raise ValueError('Empty part')
    return count

NAMES=['render.py','common.py','edit.py','poster.py','controls.py','prototype.py','court.py','rally.py','court.frag','ball.glsl','ball.frag','fiber.vert','fiber.frag','workspace.py','racquet.py','racquet.frag','racquet.vert','volley.py']
ENDS=[113,351,675,900,1076,1266,1350,1478,1575,1800,1978,2099,2296,2445,2700]

def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()

def audio_inputs(score=None):
    if score:return {"local_score_sha256":digest(score)}
    files=[ROOT/f for f in ('mix.py','cues.json','recordings.json','takes.json')]
    files.append(ROOT/'scratch'/'master.wav')
    return {f.name:digest(f) for f in files}

def fingerprint(folder):
    h=hashlib.sha256()
    for name in NAMES:
        h.update((folder/name).read_bytes())
    return h.hexdigest()

def shared_inputs():
    """A changed typeface or identity can be visible across adjacent parts."""
    files=[PROJECTS/'ink.py',ROOT/'private'/'brand.zip']
    files.extend(PROJECTS/'assets'/(k+'.ttf') for k in ('Anton','Display','Heavy','Semibold','Strong','Text'))
    return {path.name:hashlib.sha256(path.read_bytes()).hexdigest() for path in files}

def keep_sections(dest,source,settings,first,stop):
    """Carry over verified material outside a requested revision.

    All intersecting chapters are rebuilt. Each retained section keeps
    the hash of the source version that actually produced its pixels.
    """
    manifest=json.loads((source/'receipt.json').read_text(encoding='utf-8'))
    old=manifest['settings']
    for k in ('width','fps','quality','samples','crf','vectors','inputs','chapters'):
        if settings.get(k)!=old.get(k):raise ValueError(f'Cannot retain sections across a change to {k}.')
    proof=dest/'witness'
    proof.mkdir(exist_ok=True)
    inherited={}
    previous=0
    for section in manifest['sections']:
        start=section['first']
        end=start+section['frames']
        if start!=previous or end<=start:raise ValueError('Gap in original shot list.')
        previous=end
        if end>first and start<stop:continue
        name=f'frame-{start:04d}.mp4'
        src=source/name
        dst=dest/name
        if digest(src)!=section['sha256']:raise ValueError(f'Retained source changed in {name}.')
        if not dst.exists():
            tmp=dest/f'copy-{uuid.uuid4().hex[:8]}.mp4'
            shutil.copyfile(src,tmp)
            tmp.rename(dst)
        if digest(dst)!=section['sha256']:raise ValueError(f'Retained copy failed verification in {name}.')
        for item in (source/'witness').glob('*.png'):
            if start<=int(item.stem)<end and not (proof/item.name).exists():shutil.copyfile(item,proof/item.name)
        inherited[start]=section.get('source',old['source'])
    if previous!=2700:raise ValueError('Original shot list is incomplete.')
    return inherited

def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('stem')
    parser.add_argument('--fps',type=int,default=60)
    parser.add_argument('--width',type=int,default=1920)
    parser.add_argument('--quality',type=int,choices=(0,1,2),default=1)
    parser.add_argument('--samples',type=int,default=0)
    parser.add_argument('--vectors',choices=['gl','raster'],default='raster')
    parser.add_argument('--crf',type=int,default=13)
    parser.add_argument('--part',type=int,default=300)
    parser.add_argument('--cap',type=float,default=515.)
    parser.add_argument('--max-jobs',type=int,default=0)
    parser.add_argument('--adopt',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--score',type=Path,help='Existing local movie with AAC or a stereo PCM score')
    parser.add_argument('--chapters',action='store_true',help='Use 60 fps shot checkpoints and save pre-encode samples')
    parser.add_argument('--retain',help='Original chapter render stem to reuse outside the revision')
    parser.add_argument('--rebuild',type=int,nargs=2,metavar=('FIRST','STOP'),help='First frame and exclusive end to rebuild')
    args=parser.parse_args()
    if args.score:
        from restore import check_score
        args.score=args.score.resolve()
        check_score(args.score)
    if not re.fullmatch(r'[A-Za-z0-9_-]+',args.stem):parser.error('Stem must be a short project name.')
    if args.retain or args.rebuild:
        if not (args.retain and args.rebuild and args.chapters):
            parser.error('Use --retain, --rebuild and --chapters together.')
        if not re.fullmatch(r'[A-Za-z0-9_-]+',args.retain) or args.retain.casefold()==args.stem.casefold():
            parser.error('Use distinct original and revised stems.')
        if not 0<=args.rebuild[0]<args.rebuild[1]<=2700:parser.error('Invalid revision range.')
    if args.part<1 or args.cap<0:parser.error('Check the batch frame and time limits.')
    total=args.fps*45
    dest=ROOT/'scratch'/args.stem
    dest.mkdir(exist_ok=True,parents=True)
    master=args.out or ROOT/'scratch'/(args.stem+'.mp4')
    if master.exists():raise FileExistsError(master)
    params=dest/'job.json'
    settings={k:getattr(args,k) for k in ['fps','width','quality','samples','crf']}
    if args.vectors!='raster':settings['vectors']=args.vectors
    if args.chapters:
        if args.fps!=60 or args.adopt:parser.error('Chapter mode requires 60 fps and starts from verified checkpoints.')
        if not args.score and not (ROOT/'scratch'/'master.wav').exists():parser.error('Specify --score or supply the local mix.')
        settings['chapters']=ENDS
        settings['audio']=audio_inputs(args.score)
        if args.retain:
            original=ROOT/'scratch'/args.retain
            settings['retained']={'stem':args.retain,'rebuild':args.rebuild,
                                  'receipt_sha256':digest(original/'receipt.json')}
    locked=dest/'frozen-source'
    if not locked.exists():
        folder=dest/('source-'+uuid.uuid4().hex[:8])
        folder.mkdir()
        for name in NAMES:shutil.copyfile(ROOT/name,folder/name)
        folder.rename(locked)
    settings['source']=fingerprint(locked)
    settings['inputs']=shared_inputs()
    if params.exists():
        if json.loads(params.read_text(encoding='utf-8'))!=settings:
            raise ValueError(f'The picture or render settings changed since {args.stem} started. Pick a fresh stem.')
    else:params.write_text(json.dumps(settings,indent=2),encoding='utf-8')
    inherited=keep_sections(dest,original,settings,*args.rebuild) if args.retain else {}
    path=lambda i: dest/f'frame-{i:04d}.mp4'
    if args.adopt and not path(0).exists():
        inspect(args.adopt,args.width,args.fps)
        shutil.copyfile(args.adopt,path(0))
    active=0
    start=0
    parts=[]
    def queued(*command):
        guard.budget(ROOT)
        sp.run([sys.executable,str(PROJECTS/'queue_run.py'),'figma','--',sys.executable,*map(str,command)],cwd=WORKSPACE,check=True)
    while start<total:
        file=path(start)
        if not file.exists():
            if args.max_jobs>0 and active>=args.max_jobs:
                print(f'Saved through frame {start-1}. Rerun with the same arguments to continue.',flush=True)
                return
            if settings['source']!=fingerprint(locked) or settings['inputs']!=shared_inputs():
                raise RuntimeError('Picture inputs changed while making parts. Start the new edit with its own stem.')
            active+=1
            # A stopped encoder can leave a partial MP4. Only a verified segment
            # acquires the stable filename that a subsequent run will discover.
            stop=min(total,start+args.part)
            opts=['-w',args.width,'--fps',args.fps,'--start',start,'-q',args.quality,
                  '-n',args.samples,'--crf',args.crf,'--cap',args.cap,'--vectors',args.vectors]
            if args.chapters:
                # Respect the boundary of any retained material during a revision.
                prior=[int(q.stem[6:]) for q in dest.glob('frame-*.mp4') if int(q.stem[6:])>start]
                if prior:stop=min(stop,min(prior))
                ends=[k for k in ENDS if start<k<stop]+[stop]
                queued(locked/'render.py','-o',dest,*opts,'--checkpoints',*ends)
                if not file.exists():raise RuntimeError('The checkpoint produced no frames.')
            else:
                staging=dest/f'pending-{start:04d}-{uuid.uuid4().hex[:8]}.mp4'
                queued(locked/'render.py','-o',staging,*opts,'--end',stop)
                if inspect(staging,args.width,args.fps)>min(args.part,total-start):
                    raise ValueError('Segment exceeded the requested frame range.')
                if file.exists():raise FileExistsError(file)
                staging.rename(file)
            if settings['source']!=fingerprint(locked) or settings['inputs']!=shared_inputs():
                raise RuntimeError('Picture inputs changed during this segment. Start the new edit with its own stem.')
        length=inspect(file,args.width,args.fps)
        parts.append((file,length))
        start+=length
        print(f'{args.stem} {start}/{total} frames saved',flush=True)
    if start!=total:raise ValueError('Wrong frame count')
    if args.chapters:
        if settings['audio']!=audio_inputs(args.score):raise RuntimeError('Score changed before assembly.')
        receipt={'settings':settings,'picture_inputs':{k:digest(locked/k) for k in NAMES},
                 'assembly_inputs':{k:digest(ROOT/k) for k in ('build.py','segments.py','restore.py')},
                 'sections':[{'first':int(p.stem[6:]),'frames':n,'file':p.name,'sha256':digest(p),
                              'source':inherited.get(int(p.stem[6:]),settings['source'])} for p,n in parts]}
        (dest/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')
    listing='ffconcat version 1.0\n'+''.join(f"file '{p.name}'\nduration {n/args.fps:.10f}\n" for p,n in parts)
    (dest/'sequence.txt').write_text(listing,encoding='utf-8')
    silent=dest/'picture.mp4'
    if not silent.exists():
        staging=dest/('picture-'+uuid.uuid4().hex[:8]+'.mp4')
        sp.run(['ffmpeg','-hide_banner','-loglevel','error','-n','-f','concat','-safe','1','-i','sequence.txt',
                '-an','-c:v','copy','-video_track_timescale','60000',staging.name],cwd=dest,check=True)
        if inspect(staging,args.width,args.fps)!=total:raise ValueError('Joined picture has wrong frame count')
        if silent.exists():raise FileExistsError(silent)
        staging.rename(silent)
    if inspect(silent,args.width,args.fps)!=total:raise ValueError('Joined picture has wrong frame count')
    job=[ROOT/'build.py','--width',args.width,'--fps',args.fps,'--reuse',silent,master.resolve()]
    if args.score:job[1:1]=['--score',args.score]
    # The picture is stream-copied. Existing AAC packets can also pass through.
    if args.score or (ROOT/'scratch'/'master.wav').exists():sp.run([sys.executable,*map(str,job)],check=True)
    else:queued(*job)
    if args.chapters:
        receipt['picture_sha256']=digest(silent)
        receipt['master_sha256']=digest(master)
        (dest/'receipt.json').write_text(json.dumps(receipt,indent=2),encoding='utf-8')

if __name__=='__main__':main()
