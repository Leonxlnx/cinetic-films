"""First light. Transactional, single-ticket native render operations.

The editable film lives in film.py and its local shot modules. This driver
checks that the handed-off chapters really belong to those modules and that
the completed movie survives a full 2700-frame decode.
"""
from optics import ROOT,guard
import reel,film,score,score_cues,mix,conform,screening,stage
import sys,subprocess as sp,json,uuid
import soundfile as sf

BUILD=ROOT/'build'
PROOF=ROOT/'proof'
PRESET='veryfast'
CHAPTERS={
    'memory':   (0,146,17.4),
    'search':   (146,675,17.4),
    'depth':    (675,820,17.0),
    'phone':    (820,922,16.9),
    'check':    (922,1289,17.5),
    'track':    (1289,1701,17.4),
    'lift':     (1701,1939,17.6),
    'valley':   (1939,2266,18.1),
    'copy':     (2266,2700,17.3)
}
FILES={
    'all': ['film.py','reel.py','optics.py','plates.py','score.py','control.py','fonts/GoogleSans.ttf',
            'fonts/Symbols.ttf','fonts/Symbols.codepoints','assets/wordmark.svg','assets/mark.png'],
    'memory':['search.py'],
    'search':['search.py','cinema.py','dawn.py'],
    'depth':['search.py','cinema.py','dawn.py','handset.py'],
    'phone':['search.py','cinema.py','dawn.py','handset.py'],
    'check':['select_day.py','edit.py','music.py'],
    'track':['select_day.py','edit.py','music.py','proof/score-first.wav'],
    'lift':['select_day.py','edit.py','music.py','flight.py','outro.py','dawn.py','proof/score-first.wav'],
    'valley':['select_day.py','edit.py','flight.py','outro.py'],
    'copy':['select_day.py','edit.py','flight.py','outro.py']
}
assert list(CHAPTERS.values())[0][0]==0 and list(CHAPTERS.values())[-1][1]==2700
assert all(x[1]==y[0] for x,y in zip(list(CHAPTERS.values())[:-1],list(CHAPTERS.values())[1:]))

def identity(name):
    a,b,q=CHAPTERS[name]
    sources=FILES['all']+FILES[name]+[f'assets/{k:03}.jpg' for k in film.ORDER]
    hashes={k:conform.digest(ROOT/k) for k in sources}
    return {'rate':60,'raster':[1920,1080],'start':a,'end':b,'crf':q,'preset':PRESET,'shutter':'motion','sources':hashes}

def folder(name):
    return BUILD/f'shot-{name}.mp4'

def receipt(name):
    return BUILD/f'shot-{name}.seal.json'

def valid(name,quiet=False):
    if not receipt(name).exists() or not folder(name).exists():return False
    s=json.loads(receipt(name).read_text('utf-8'))
    ok=s['input']==identity(name) and s['sha256']==conform.digest(folder(name))
    if not quiet:print('Valid' if ok else 'Changed',name,flush=True)
    return ok

def prepare():
    guard.budget(ROOT)
    PROOF.mkdir(exist_ok=True)
    BUILD.mkdir(exist_ok=True)
    import geometry,catalog
    conform.dump(PROOF/'geometry.json',geometry.check())
    catalog.record()
    tmp=BUILD/'score.part.wav'
    sf.write(tmp,score.music(),score.SR,subtype='PCM_24')
    tmp.replace(PROOF/'score-first.wav')
    mix.compose()
    print('Prepared',conform.digest(mix.MIX),flush=True)

def render(name,force=False):
    guard.budget(ROOT)
    if not force and valid(name):return
    inp=identity(name)
    a,b,q=CHAPTERS[name]
    shot=reel.render(film,folder(name).stem,1920,a,b,None,q,PRESET,'motion',False,'build')
    info=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_streams','-of','json',str(shot)]))['streams'][0]
    assert int(info['nb_frames'])==b-a and info['width']==1920 and info['height']==1080
    assert inp==identity(name),'Source changed while a shot was being rendered.'
    conform.dump(receipt(name),{'input':inp,'sha256':conform.digest(shot),'bytes':shot.stat().st_size,
                                 'utc':reel.stamp(),'stream':info})
    print('Sealed',name,round(shot.stat().st_size/1048576,3),'MiB',flush=True)

def join():
    guard.budget(ROOT)
    parts=[]
    size=0
    for name,(a,b,q) in CHAPTERS.items():
        if not valid(name):raise RuntimeError('Missing or changed shot '+name)
        parts.append((folder(name),b-a))
        size+=folder(name).stat().st_size
    print(len(parts),'shots',round(size/1048576,3),'MiB before music',flush=True)
    picture=BUILD/'native-picture.mp4'
    tmp_picture=BUILD/f'assemble-{uuid.uuid4().hex}.mp4'
    # Each CRF can carry a distinct picture parameter set. Keep the inline
    # SPS/PPS at IDR boundaries when combining the sealed AVC packets.
    order=BUILD/'native.ffconcat'
    order.write_text(''.join(f'file {p.name}\nduration {n/60:.9f}\n' for p,n in parts),'ascii')
    sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-n','-threads','1',
            '-f','concat','-safe','1','-auto_convert','1','-i',str(order),
            '-an','-map','0:v:0','-c:v','copy','-video_track_timescale','60000',
            '-bsf:v','setts=pts=PTS:dts=STARTDTS+N/(60*TB):duration=1/(60*TB)',
            '-movflags','+faststart',str(tmp_picture)],check=True)
    tmp_picture.replace(picture)
    assert sf.info(mix.MIX).frames==score.SR*45
    candidate=BUILD/'delivery.part.mp4'
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-y','-threads','1','-i',str(picture),
         '-threads','1','-i',str(mix.MIX),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
         '-c:v','copy','-video_track_timescale','60000','-c:a','aac','-b:a','256k','-ac','2','-ar','48000',
         '-threads','1','-metadata','title=First light','-metadata','comment=Independent editorial study of Google Photos on Android. Music by LiQWYD. Photography by Sonse. See accompanying credits.',
         '-movflags','+faststart',str(candidate)]
    sp.run(cmd,check=True)
    technical,matches=conform.check(candidate,'final',native=True,listen=False)
    def picture_md5(path,t=0):
        return sp.check_output(['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode',
           '-threads','1','-filter_threads','1','-ss',f'{t:.6f}','-i',str(path),'-map','0:v:0','-an',
           '-frames:v','1','-threads','1','-pix_fmt','yuv420p','-f','md5','-']).strip()
    seeks={}
    for name in ('phone','check','valley','copy'):
        start=CHAPTERS[name][0]
        a=picture_md5(folder(name))
        b=picture_md5(candidate,start/60)
        assert a==b,(start,a,b)
        seeks[start]=a.decode()
        print('Matched source after seek to',start,seeks[start],flush=True)
    decoded=sp.run(['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode','-threads','1',
                    '-filter_threads','1','-i',str(candidate),'-map','0:v:0','-an','-threads','1','-progress','pipe:1',
                    '-fps_mode','passthrough','-f','null','-'],capture_output=True,check=True)
    assert not decoded.stderr,decoded.stderr[:550]
    count=int(decoded.stdout.decode().rsplit('frame=',1)[1].splitlines()[0])
    assert count==2700
    poster=BUILD/'poster-next.jpg'
    screening.poster(candidate,screening.POSTER,poster)
    summary={'utc':reel.stamp(),'chapters':{c:json.loads(receipt(c).read_text('utf-8'))['sha256'] for c in CHAPTERS},
             'movie':{'sha256':technical['sha256'],'bytes':technical['bytes']},
             'poster':{'sha256':conform.digest(poster),'bytes':poster.stat().st_size,'frame':screening.POSTER},
             'mix_sha256':conform.digest(mix.MIX),'meter':technical['metrics'],'evidence':technical['source_checks'],
             'decoded_frames':count,'independent_seek_md5':seeks}
    candidate.replace(ROOT/'final.mp4')
    poster.replace(ROOT/'poster.jpg')
    conform.dump(ROOT/'matches.json',matches)
    conform.dump(PROOF/'delivery.json',summary)
    print(json.dumps(summary,indent=2),flush=True)

def finish_now():
    for chapter in CHAPTERS:render(chapter)
    join()

if __name__=='__main__':
    args=sys.argv[1:]
    if not args:raise SystemExit('Use prepare, join or chapter names: '+' '.join(CHAPTERS))
    if args==['finish']:finish_now()
    elif args==['prepare']:prepare()
    elif args==['join']:join()
    else:
        force='--force' in args
        for name in args:
            if name=='--force':continue
            if name not in CHAPTERS:raise SystemExit(f'Unknown chapter {name!r}')
            render(name,force)

