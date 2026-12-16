"""Assemble Why five? in reviewable sections with exact source and sample receipts.

Run through projects/queue_run.py. One call creates a fresh edition or resumes
an interrupted one. Stable chapter directories contain complete encodes only.
"""
from pathlib import Path
from argparse import ArgumentParser
import re,sys,hashlib,time,json,subprocess as sp,shutil,uuid
from fractions import Fraction
from collections import deque
from datetime import datetime,timezone
SCRIPT=Path(__file__).resolve()
BASE=SCRIPT.parent if SCRIPT.parent.name!='sealed' else SCRIPT.parents[3]
SCRATCH=BASE/'scratch'
sys.path.insert(0,str(BASE.parent))
import guard
guard.gentle()
FPS=60
END=2688
BREAKS=[0,66,182,251,354,445,554,704,781,849,961,1046,1147,1203,1305,1422,
        1512,1638,1739,1829,1931,2015,2111,2217,2311,2421,2535,END]
# Source RGB on both sides of each join, plus direct witnesses of each
# dimension, printed word, cue, field action and fastest exchange.
PICKS=[0,8,25,36,49,82,129,161,179,180,181,198,204,217,234,248,266,292,
       312,319,333,348,369,412,421,457,496,518,528,543,568,589,613,634,674,698,
       717,733,749,762,776,786,792,797,802,811,824,842,868,894,918,931,952,974,
       992,1005,1021,1032,1058,1082,1092,1110,1121,1138,1158,1167,1172,1183,1197,
       1211,1226,1236,1258,1274,1282,1301,1316,1347,1395,1405,1418,1430,1441,
       1486,1517,1557,1593,1627,1658,1685,1691,1702,1726,1752,1783,1799,
       1818,1833,1849,1858,1864,1870,1878,1889,1905,1922,1952,1974,1997,2009,
       2032,2056,2067,2075,2091,2123,2173,2186,2191,2197,2208,2222,2241,2276,2282,
       2291,2299,2304,2314,2332,2366,2377,2387,2398,2415,2423,2436,2450,2462,2480,
       2502,2524,2551,2611,2687,86,490,498,535,537,841,873,941,1144,1201,1498,
       1534,1668,1689,1873,1884,2070,2223,2269,2289,2398,2449,2482,
       2187,2188,274,325,330,1169,1174,1281,1449,1519,1520,311,331,338,265,
       1091,1095,1110,1117,1126,397,403,420,1198,2303,2304]
TITLE='Why five? | Study mode in ChatGPT'
CREDIT='"Cipher" Kevin MacLeod (incompetech.com). Licensed under Creative Commons Attribution 4.0.'
NOTE='Independent motion study. Illustrative conversation. No endorsement by OpenAI.'
OTHER={'master.py','verify.py','listen.py','poster.py','match_audio.py','contacts.py','mix_parts.py','layout_check.py'}
def hash_file(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def identity(items):
    return hashlib.sha256(json.dumps(items,ensure_ascii=True,sort_keys=True).encode()).hexdigest()
def load(path):return json.loads(path.read_text(encoding='utf-8'))
def save(path,info):
    if path.exists():raise FileExistsError(path)
    temp=path.with_name('temp-'+uuid.uuid4().hex)
    temp.write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf-8')
    temp.rename(path)
def stamp():return datetime.now(timezone.utc).isoformat(timespec='seconds')
def new_dir(parent):
    temp=parent/('temp-'+uuid.uuid4().hex)
    temp.mkdir()
    return temp
def promote(source,target):
    # All temporary directories are created directly beside their final name.
    root=source.parent.resolve()
    if not root.is_relative_to(SCRATCH.resolve()) or target.resolve().parent!=root:
        raise ValueError('Unsafe checkpoint location')
    if not re.fullmatch('temp-[0-9a-f]{32}',source.name):raise ValueError('Invalid staging name')
    if target.exists():raise FileExistsError(target)
    source.rename(target)
def destination(stem):
    if not re.fullmatch('[A-Za-z0-9][A-Za-z0-9_-]{0,62}',stem):
        raise ValueError('Use a name of at most 63 letters, digits, underscores or hyphens.')
    return SCRATCH/stem
def project_record(folder):
    files=sorted(p for p in folder.iterdir() if p.suffix in ('.vert','.frag','.glsl','.py') and p.name not in OTHER)
    hashes={p.name:hash_file(p) for p in files}
    return hashes
def external(sources,sound):
    targets={'../ink.py':None,'../guard.py':None}
    for item in sources:
        name=item['file']
        if not sound and Path(name).suffix in ('.mp3','.ogg'):continue
        targets[name]=item['sha256']
    actual={}
    for name,expected in targets.items():
        path=(BASE/name).resolve()
        if not path.is_relative_to(BASE.parent.resolve()):raise ValueError(name)
        actual[name]=hash_file(path)
        if expected and actual[name]!=expected:raise ValueError(f'Asset differs from sources.json at {name}')
    return actual
def inspect(path,kind='v',width=1920):
    data=sp.check_output(['ffprobe','-v','error','-select_streams',kind+':0','-show_streams','-of','json',str(path)])
    records=json.loads(data)['streams']
    if not records:raise ValueError(f'No {kind} track in {path.name}.')
    record=records[0]
    if abs(float(record.get('start_time','0')))>1.e-6:raise ValueError(f'Unexpected start in {path.name}')
    if kind=='a':
        length=Fraction(record['time_base'])*int(record['duration_ts'])
        if abs(length-Fraction(END,FPS))>Fraction(1,48000):raise ValueError(f'Expected {END/FPS} s of audio. Got {float(length)} s.')
        if int(record['sample_rate'])!=48000 or int(record['channels'])!=2:
            raise ValueError('Choose an existing 48 kHz stereo score.')
        codec=record['codec_name']
        if codec!='aac' and not codec.startswith('pcm_'):raise ValueError('Choose a PCM or AAC score.')
        return codec
    expected={'width':width,'height':width*9//16,'codec_name':'h264','sample_aspect_ratio':'1:1',
              'field_order':'progressive','pix_fmt':'yuv420p','color_range':'tv',
              'color_space':'bt709','color_transfer':'bt709','color_primaries':'bt709'}
    for key,value in expected.items():
        if record.get(key)!=value:raise ValueError(f'Unexpected {key} in {path.name} ({record.get(key)})')
    n=int(record['nb_frames'])
    if n<1 or Fraction(record['avg_frame_rate'])!=FPS:raise ValueError(f'Check frame count or rate in {path.name}.')
    if abs(Fraction(record['time_base'])*int(record['duration_ts'])-Fraction(n,FPS))>Fraction(1,60000):
        raise ValueError(f'Duration differs from frame count in {path.name}.')
    return n
def make_plan(dest,args):
    if dest.exists() or dest.with_suffix('.mp4').exists():raise FileExistsError(dest)
    folder=new_dir(SCRATCH)
    sealed=folder/'sealed'
    sealed.mkdir()
    for name in project_record(BASE):
        shutil.copyfile(BASE/name,sealed/name)
    shutil.copyfile(BASE/'master.py',sealed/'master.py')
    shutil.copyfile(BASE/'sources.json',sealed/'sources.json')
    graph=project_record(sealed)
    if graph!=project_record(BASE):raise RuntimeError('Source changed during snapshot.')
    assets=external(load(sealed/'sources.json'),not args.score)
    picture={}
    for name,collection in [('sources',graph),('assets',assets)]:
        picture[name]={k:v for k,v in collection.items() if not k.endswith(('.ogg','.mp3','score.py','tones.py'))}
    recipe={'fps':FPS,'frames':END,'width':args.width or 1920,
            'quality':2 if args.quality is None else args.quality,
            'crf':args.crf or 16.,'engine':args.engine or 'gl','breaks':BREAKS}
    plan={'created_utc':stamp(),'edition':dest.name,'recipe':recipe,'witnesses':PICKS,
          'hashes':graph,'external':assets,'picture_source':identity(picture),
          'registry':hash_file(sealed/'sources.json'),'assembler':hash_file(sealed/'master.py'),
          'audio':{'kind':'recordings','credit':CREDIT}}
    if args.score:
        local=args.score.resolve()
        codec=inspect(local,'a')
        filename='source'+local.suffix.lower()
        shutil.copyfile(local,folder/filename)
        plan['audio']={'kind':'local','file':filename,'sha256':hash_file(folder/filename),
                       'codec':codec,'credit':args.credit or ''}
        if args.cues:
            entries=load(args.cues)
            if not isinstance(entries,list):raise ValueError('Expected an array of cue records.')
            shutil.copyfile(args.cues,folder/'cues.json')
            plan['audio']['cues_sha256']=hash_file(folder/'cues.json')
    if args.retain:
        orig=destination(args.retain)
        approved=load(orig/'receipt.json')
        if approved['recipe']!=recipe:raise ValueError('A revised shot must match the original encoding settings.')
        if not args.rebuild:
            # A sound-only conform can carry over every printed frame
            # when all artwork, timing and visual inputs are unchanged.
            if approved['picture_source']!=plan['picture_source'] or any(
                row['picture_source']!=plan['picture_source'] for row in approved['sections']):
                raise ValueError('The retained picture has different inputs. Select the shots to rebuild.')
        journal={'edition':orig.name,'rebuild':args.rebuild,'receipt_sha256':hash_file(orig/'receipt.json')}
        previous=0
        for line in approved['sections']:
            start,stop=line['first'],line['stop']
            if start!=previous or not start<stop<=END:raise ValueError('Incomplete original.')
            previous=stop
            if args.rebuild and stop>args.rebuild[0] and start<args.rebuild[1]:continue
            chapter=f'shot-{start:04d}'
            validate_section(orig/chapter,line)
            shutil.copytree(orig/chapter,folder/chapter)
            validate_section(folder/chapter,line)
        if previous!=END:raise ValueError('Incomplete original.')
        plan['retained']=journal
    save(folder/'plan.json',plan)
    promote(folder,dest)
def verify_plan(dest,plan):
    sealed=dest/'sealed'
    if project_record(sealed)!=plan['hashes']:raise ValueError('Frozen renderer changed.')
    if hash_file(SCRIPT)!=plan['assembler']:raise ValueError('Resume with the assembly script in the sealed source.')
    if hash_file(sealed/'sources.json')!=plan['registry']:raise ValueError('Frozen credits changed.')
    ext=external(load(sealed/'sources.json'),plan['audio']['kind']=='recordings')
    if ext!=plan['external']:raise ValueError('External inputs changed. Start a fresh edition.')
def sound(dest,plan):
    spec=plan['audio']
    if spec['kind']=='local':
        path=dest/spec['file']
        if hash_file(path)!=spec['sha256']:raise ValueError('Local score changed.')
        if spec.get('cues_sha256') and hash_file(dest/'cues.json')!=spec['cues_sha256']:
            raise ValueError('Cue file changed.')
        return path,spec.copy()
    folder=dest/'sound'
    if not folder.exists():
        from score import complete
        stage=new_dir(dest)
        guard.budget(BASE)
        mix=complete()
        mix.export(stage/'score.wav',stage/'cues.json')
        inspect(stage/'score.wav','a')
        info={'kind':'recordings','file':'sound/score.wav','credit':CREDIT,
              'sha256':hash_file(stage/'score.wav'),'cues_sha256':hash_file(stage/'cues.json'),
              'events':len(mix.rows)}
        save(stage/'receipt.json',info)
        promote(stage,folder)
    info=load(folder/'receipt.json')
    if info['cues_sha256']!=hash_file(folder/'cues.json') or info['sha256']!=hash_file(folder/'score.wav'):
        raise ValueError('Sound or cue file changed.')
    return folder/'score.wav',info
def validate_section(folder,line):
    if line!=load(folder/'receipt.json'):raise ValueError(f'Edited receipt in {folder.name}.')
    if line['sha256']!=hash_file(folder/'clip.mp4'):raise ValueError(f'Changed picture in {folder.name}.')
    for name,want in line['originals'].items():
        if hash_file(folder/name)!=want:raise ValueError(f'Changed RGB witness in {folder.name}.')
def sections(dest,check=True):
    rows=[]
    for folder in sorted(dest.glob('shot-[0-9][0-9][0-9][0-9]')):
        line=load(folder/'receipt.json')
        if int(folder.name[5:])!=line['first'] or not 0<=line['first']<line['stop']<=END:
            raise ValueError(f'Inconsistent range in {folder.name}.')
        if rows and rows[-1]['stop']>line['first']:raise ValueError('Overlapping sections.')
        if check:validate_section(folder,line)
        rows.append(line)
    return rows
def gap(rows):
    frame=0
    for row in rows:
        if row['first']>frame:return frame,row['first']
        frame=row['stop']
    return frame,END
def capture(stage,dest,plan,start,end,deadline):
    from film import sample_count
    from paper import encode,np
    folder=new_dir(dest)
    recipe=plan['recipe']
    width=recipe['width']
    keep=set(plan['witnesses'])|{start,start+1}
    edge=deque(maxlen=2)
    samples=[]
    originals={}
    def snapshot(f,raw):
        name=f'{f:04d}.png'
        if name in originals:return
        pixels=np.frombuffer(raw,np.uint8).reshape((width*9//16,width,3))[::-1].copy()
        encode(folder/name,pixels)
        originals[name]=hash_file(folder/name)
    def witness(f,raw):
        edge.append((f,raw))
        samples.append(sample_count(f/FPS,stage.q))
        if f in keep:snapshot(f,raw)
    begin=time.monotonic()
    clip=folder/'clip.mp4'
    stop=stage.film(clip,start,end,recipe['crf'],witness,deadline)
    if inspect(clip,width=width)!=stop-start:raise ValueError('Actual and requested frame counts differ.')
    for f,raw in edge:snapshot(f,raw)
    elapsed=round(time.monotonic()-begin,3)
    record={'first':start,'stop':stop,'file':f'shot-{start:04d}/clip.mp4',
            'sha256':hash_file(clip),'originals':originals,'picture_source':plan['picture_source'],
            'samples':samples,'seconds':elapsed,'driver':stage.ctx.info['GL_RENDERER']}
    save(folder/'receipt.json',record)
    promote(folder,dest/f'shot-{start:04d}')
    print(f'Saved frames {start} through {stop-1} in {elapsed:.1f} s',guard.report(BASE),flush=True)
    return record
def assemble(dest,rows,plan,audio,track):
    if gap(rows)!=(END,END):raise ValueError('Gaps remain.')
    final=dest.with_suffix('.mp4')
    if final.exists():raise FileExistsError(final)
    picture=dest/'picture.mp4'
    listing='ffconcat version 1.0\n'+''.join(
        f"file '{item['file']}'\nduration {(item['stop']-item['first'])/FPS:.10f}\n" for item in rows)
    manifest=dest/'sequence.txt'
    manifest.write_text(listing,encoding='utf-8')
    stage=dest/('concatenated-'+uuid.uuid4().hex+'.mp4')
    base=['ffmpeg','-hide_banner','-v','error','-n']
    sp.run([*base,'-f','concat','-safe','1','-i','sequence.txt','-map','0:v:0','-c:v','copy',
            '-movie_timescale','60000','-video_track_timescale','60000',stage.name],check=True,cwd=dest)
    width=plan['recipe']['width']
    if inspect(stage,width=width)!=END:raise ValueError('Assembled frame count.')
    if picture.exists():
        if hash_file(picture)!=hash_file(stage):raise ValueError('Existing picture differs from assembly.')
    else:stage.rename(picture)
    audio_codec=inspect(audio,'a')
    args=['-c:a','copy'] if audio_codec=='aac' else ['-c:a','aac','-b:a','320k','-threads:a','1']
    temp=dest/('mix-'+uuid.uuid4().hex+'.mp4')
    sp.run([*base,'-i',str(picture),'-i',str(audio),'-map','0:v:0','-map','1:a:0','-map_metadata','-1',
            # Even a two-frame checkpoint retains the same two-frame DTS
            # lead as a full chapter. Preserve every presentation time.
            '-c:v','copy','-bsf:v','setts=pts=PTS:dts=(N-2)*1000:duration=1000',
            *args,'-metadata','title='+TITLE,'-metadata','comment='+NOTE+' '+track['credit'],
            '-movie_timescale','60000','-video_track_timescale','60000','-movflags','+faststart',str(temp)],check=True)
    if inspect(temp,width=width)!=END or inspect(temp,'a')!='aac':raise ValueError('Finished streams.')
    receipt={'created_utc':stamp(),'edition':dest.name,'recipe':plan['recipe'],'sections':rows,'audio':track,
             'picture_source':plan['picture_source'],'plan_sha256':hash_file(dest/'plan.json'),
             'picture_sha256':hash_file(picture),'master_sha256':hash_file(temp)}
    save(dest/'receipt.json',receipt)
    temp.rename(final)
    print('Finished',final,receipt['master_sha256'],flush=True)
def main(args):
    tic=time.monotonic()
    SCRATCH.mkdir(exist_ok=True)
    dest=destination(args.stem)
    if not dest.exists():
        if args.check:raise FileNotFoundError(dest)
        make_plan(dest,args)
    plan=load(dest/'plan.json')
    verify_plan(dest,plan)
    config=plan['recipe']
    for k in ('width','crf','engine','quality'):
        if getattr(args,k) is not None and config[k]!=getattr(args,k):raise ValueError('Setting changed. Use a new edition.')
    if args.score and plan['audio'].get('sha256')!=hash_file(args.score):raise ValueError('Choose a new edition for a new score.')
    if args.retain and plan.get('retained',{}).get('edition')!=args.retain:raise ValueError('Changed original.')
    if args.rebuild and plan.get('retained',{}).get('rebuild')!=args.rebuild:raise ValueError('Changed edit.')
    if args.cues and hash_file(args.cues)!=plan['audio'].get('cues_sha256'):raise ValueError('Changed cues.')
    if args.credit and args.credit!=plan['audio'].get('credit'):raise ValueError('Changed credit.')
    rows=sections(dest)
    first,limit=gap(rows)
    print('Saved',sum(r['stop']-r['first'] for r in rows),'of',END,'frames. Next frame',first,flush=True)
    if (dest/'receipt.json').exists():
        rec=load(dest/'receipt.json')
        if rec['sections']!=rows or hash_file(dest/'plan.json')!=rec['plan_sha256']:
            raise ValueError('Edition manifest changed after assembly.')
        if rec['master_sha256']!=hash_file(dest.with_suffix('.mp4')):raise ValueError('Finished movie changed.')
        print('Verified',rec['master_sha256'],flush=True)
        return
    if args.check:return
    sys.path.insert(0,str(dest/'sealed'))
    audio,track=sound(dest,plan)
    if first<args.stop:
        from film import Movie,FRAME_COUNT
        if FRAME_COUNT!=END:raise ValueError('Expected a 2688-frame edit.')
        stage=Movie(config['width'],config['quality'],config['engine'])
        deadline=tic+args.cap if args.cap>0. else None
        try:
            while first<args.stop:
                limit=min(args.stop,limit,next(k for k in BREAKS if k>first))
                piece=capture(stage,dest,plan,first,limit,deadline)
                rows.append(piece)
                rows.sort(key=lambda v:v['first'])
                first,limit=gap(rows)
                if deadline and time.monotonic()>=deadline-5.:break
        finally:stage.close()
    verify_plan(dest,plan)
    if first==END:
        assemble(dest,sections(dest),plan,*sound(dest,plan))
    else:print(f'Checkpoint. Use {dest.name} again to continue at {first}.',flush=True)
if __name__=='__main__':
    a=ArgumentParser(description=__doc__)
    a.add_argument('stem',help='New or interrupted local edition name')
    a.add_argument('-w','--width',type=int)
    a.add_argument('-q','--quality',type=int,choices=(0,1,2))
    a.add_argument('--crf',type=float)
    a.add_argument('--engine',choices=('gl','cpu'))
    a.add_argument('--cap',type=float,default=660.,help='Time limit for the current queue ticket in seconds')
    a.add_argument('--stop',type=int,default=END,help='Optional exclusive frame to stop this ticket')
    a.add_argument('--score',type=Path,help='Existing 44.80 s stereo 48 kHz PCM or AAC score')
    a.add_argument('--credit',help='Music credit for that recording')
    a.add_argument('--cues',type=Path,help='Cue list for that recording')
    a.add_argument('--retain',help='Keep encoded material from an earlier edition. Without --rebuild only the sound can change.')
    a.add_argument('--rebuild',type=int,nargs=2,metavar=('FIRST','STOP'))
    a.add_argument('--check',action='store_true',help='Verify stored hashes without rendering')
    p=a.parse_args()
    if p.width is not None and (p.width<256 or p.width%32):a.error('Use a width divisible by 32.')
    if p.crf is not None and not 1<=p.crf<=51:a.error('Use a CRF from 1 to 51.')
    if p.cap<0 or not 0<=p.stop<=END:a.error('Invalid ticket bounds.')
    if (p.credit or p.cues) and not p.score:a.error('--credit and --cues describe a supplied --score.')
    if p.rebuild and not p.retain:a.error('Name the edition to keep with --retain.')
    if p.retain and (p.stem.lower()==p.retain.lower() or (p.rebuild and not 0<=p.rebuild[0]<p.rebuild[1]<=END)):
        a.error('Use distinct editions and a valid half-open frame range.')
    main(p)
