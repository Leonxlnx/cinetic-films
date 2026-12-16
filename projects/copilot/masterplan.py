"""Master timeline, exact assembly and frozen rendering inputs."""
from device import *
from fractions import Fraction
from guard import report
import hashlib,subprocess,zipfile,argparse
from film import PARTS
from sources import source_files
from prepare import fonts
CHAPTERS=list(PARTS)
assert all(prev[2]==nxt[1] for prev,nxt in zip(CHAPTERS,CHAPTERS[1:]))
LENGTH=CHAPTERS[-1][2]
FPS=60
PATH=ROOT/'parts'
# In addition to both sides of each join, retain raw camera hashes for
# key UI, movement and material samples inside the chapters.
WITNESSES=(13,35,65,92,185,248,375,401,426,621,724,737,889,900,924,925,983,1006,
           1161,1174,1351,1398,1450,1517,1548,1549,1584,1592,1600,1603,1617,
           1618,1679,1880,1907,2047,2141,2156,2264,2356,2358,2477,2607)
SETTINGS=dict(width=1920,height=1080,fps=60,spatial=2,temporal=6,crf=13,edition=0,profile='bt709-limited-420')
def file_hash(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(path,data):
    staging=path.with_suffix('.next')
    staging.write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
    os.replace(staging,path)
def valid(name):
    if not name or not name.replace('-','').replace('_','').isalnum():raise ValueError('Choose a local version name')
    return name
@lru_cache(maxsize=2048)
def cached(path,size,mtime):
    return file_hash(path)
def stable(path):
    stat=path.stat()
    return cached(path,stat.st_size,stat.st_mtime_ns)
def design():
    scripts=('device diecut divide editor entry export film geometry hint letter master masterplan '
             'needle official overture paper pin pleat prepare press register rhetoric score '
             'signet sources stage transfer traverse').split()
    shaders=('cast.frag cast.vert endfold.glsl hold.glsl overtone.glsl '
             'direction.glsl grade.frag groove_bend.glsl groove_light.glsl key.frag '
             'lens.glsl press.frag press.vert quad.frag quad.vert scoreline.frag scoreline.vert '
             'sheaf.frag sheaf.vert sum.frag traverse.frag traverse.vert').split()
    files=[ROOT/(name+'.py') for name in scripts]+[ROOT/name for name in shaders]
    files+=[ROOT.parent/'guard.py',ROOT.parent/'ink.py']
    return files

def inputs():
    files=design()
    receipts=[ROOT/'cues.json',ROOT/'source-inputs.json']
    notes=json.loads(receipts[0].read_text('utf8'))
    media=[ROOT/'monitor.wav',*fonts()]
    media+=[path for group in source_files(notes).values() for path in group]
    doc=dict(code={f.name:file_hash(f) for f in files},
             assets={f.relative_to(ROOT.parent).as_posix():stable(f) for f in media},
             records={f.name:file_hash(f) for f in receipts},
             schedule=[list(s) for s in CHAPTERS],settings=SETTINGS)
    stamp=hashlib.sha256(json.dumps(doc,sort_keys=True).encode()).hexdigest()
    doc['hash']=stamp
    return doc,files+receipts
def info(path):
    fields='stream=codec_name,width,height,pix_fmt,sample_aspect_ratio,field_order,color_range,color_space,color_transfer,color_primaries,avg_frame_rate,nb_frames,channels,sample_rate'
    return json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries',fields,'-of','json',str(path)]))['streams']
def version(files,path):
    with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
        for f in files:z.write(f,f.relative_to(ROOT.parent).as_posix())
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
        '-t',str(count/FPS),'-map','0:v','-map','1:a','-c:v','copy','-video_track_timescale','15360','-movie_timescale','48000',
        '-c:a','aac','-b:a','256k','-ar','48000','-movflags','+faststart',str(path)]
    subprocess.run(cmd,check=True)
    return timing(path,count)
