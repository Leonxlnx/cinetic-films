"""Production timeline, source lock and exact frame-based concat helpers."""
from build import *
import os
from fractions import Fraction
from retrieve import existing

# Each interval is [first, stop). Time within a shot uses absolute frames.
CHAPTERS=[
    ('Microphone',0,124),('Rush hour',124,431),('Control Center',431,677),
    ('Silence',677,985),('Sound port',985,1126),('Return to the avenue',1126,1293),
    ('Street to water',1293,1444),('Reflection',1444,1724),('Stereo pair',1724,1992),
    ('Song title',1992,2216),('Magnetic capture',2216,2371),('Detent',2371,2412),
    ('Signature',2412,2646)]
assert all(prev[2]==nxt[1] for prev,nxt in zip(CHAPTERS,CHAPTERS[1:]))
LENGTH=CHAPTERS[-1][2]
FPS=60
PATH=ROOT/'parts'
SETTINGS=dict(width=1920,height=1080,fps=60,samples=4,temporal=7,crf=14,profile='bt709-limited-420')
def file_hash(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(path,data):
    staging=path.with_suffix('.next')
    staging.write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
    os.replace(staging,path)
def valid(name):
    if not name or not name.replace('-','').replace('_','').isalnum():raise ValueError('Choose a local version name')
    return name
def inputs():
    py=('cut','core','reflection','shutter','contact','presence','phone','typeplate','boulevard','city','light',
        'weave','reservoir','scorestage','scoreglass','split_edges','mix','spectrum','render','build',
        'prepare','bake','retrieve','masterplan','master')
    files=[ROOT/(name+'.py') for name in py]
    files+=sorted(f for f in ROOT.iterdir() if f.suffix in ('.vert','.frag','.glsl'))
    receipts=[ROOT/f for f in ('artwork.json','sources.json','cues.json','requirements.txt')]
    shared=('Book.ttf','Text.ttf','Semibold.ttf','apple-white.svg')
    folder=ROOT/'source' if all((ROOT/'source'/n).exists() for n in shared) else ROOT.parent/'assets'
    reference=ROOT/'presence.npz'
    if not reference.exists():reference=ROOT/'presence-b.npz'
    media=[existing(f) for f in ('airpods.npz','airpods-pro.usdz','music.svg','ios-panel.png')]
    media+=[folder/f for f in shared]+[reference,ROOT.parent/'ink.py']
    media+=[ROOT/f for f in ('levels.npy','bands.npy','visibility.npz','monitor.wav')]
    doc=dict(code={f.name:file_hash(f) for f in files},
             assets={f.name:file_hash(f) for f in media},
             records={f.name:file_hash(f) for f in receipts},
             schedule=[list(s) for s in CHAPTERS],settings=SETTINGS)
    stamp=hashlib.sha256(json.dumps(doc,sort_keys=True).encode()).hexdigest()
    doc['hash']=stamp
    return doc,files+receipts
def chapter_at(i):
    return next(row for row in CHAPTERS if row[1]<=i<row[2])
def missing(chunks):
    first=0
    for q in sorted(chunks,key=lambda z:z['first']):
        if q['first']<first or q['stop']<=q['first'] or q['stop']>LENGTH:
            raise ValueError(('Invalid intervals',first,q))
        if q['first']>first:return first,min(q['first'],chapter_at(first)[2])
        first=q['stop']
    return (first,chapter_at(first)[2]) if first<LENGTH else (LENGTH,LENGTH)
def part_path(q):
    p=PATH/valid(q['owner'])/q['file']
    if p.name!=q['file'] or p.parent!=PATH/q['owner']:raise ValueError(q['file'])
    return p
def verify_video(v,count):
    assert [v['width'],v['height']]==[1920,1080]
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p'
    assert v['sample_aspect_ratio']=='1:1' and v['field_order']=='progressive'
    assert v['color_range']=='tv' and all(v[k]=='bt709' for k in ('color_space','color_transfer','color_primaries'))
    assert v['avg_frame_rate']=='60/1' and int(v['nb_frames'])==count
def timing(path,count=LENGTH):
    fields='stream=codec_type,start_pts,duration_ts,time_base:packet=pts,duration'
    cmd=['ffprobe','-v','error','-select_streams','v:0','-show_entries',fields,'-of','json',str(path)]
    data=json.loads(subprocess.check_output(cmd))
    t=data['streams'][0]
    step=Fraction(1,FPS)/Fraction(t['time_base'])
    assert step.denominator==1 and int(t['start_pts'])==0
    pts=sorted(int(p['pts']) for p in data['packets'])
    wrong=[(k,v) for k,v in enumerate(pts) if v!=k*step]
    durations=sorted(set(int(p['duration']) for p in data['packets']))
    if len(pts)!=count or wrong or durations!=[int(step)]:raise ValueError((len(pts),wrong[:8],durations))
    cmd=['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=start_pts,duration_ts,time_base','-of','json',str(path)]
    sound=json.loads(subprocess.check_output(cmd))['streams'][0]
    assert int(sound['start_pts'])==0
    assert int(sound['duration_ts'])*Fraction(sound['time_base'])==Fraction(count,FPS)
    return dict(video=t,audio=sound,frames=len(pts),step=int(step),unexpected=len(wrong))
def assembly(index,entries,path,count=LENGTH):
    lines=['ffconcat version 1.0']
    for src,n in entries:
        local=os.path.relpath(src,index.parent).replace('\\','/')
        if "'" in local:raise ValueError(local)
        lines.append("file '"+local+"'")
        lines.append(f'duration {n/FPS:.12f}')
    index.write_text('\n'.join(lines)+'\n','utf8')
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2','-f','concat','-safe','0','-i',str(index),'-i',str(ROOT/'monitor.wav'),
        '-t',str(count/FPS),'-map','0:v','-map','1:a','-c:v','copy','-video_track_timescale','15360',
        '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(path)]
    subprocess.run(cmd,check=True)
    return timing(path,count)
