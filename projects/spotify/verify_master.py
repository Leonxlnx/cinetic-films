"""Independent checks on the delivered bitstream and selected one-to-one contact strips."""
from common import *
import subprocess as sp
import struct
import recap,listening,playback_check
from render import digest

# Center of the region worth inspecting. Coordinates are physical output pixels.
POINTS=[
 [254,297,512], [422,1353,528], [747,934,514], [928,1351,908],
 [1041,1347,537], [1125,423,457], [1350,903,441], [1434,1143,913],
 [1575,960,534], [1856,1067,529], [2025,806,181], [2250,605,540]
]
EXTRA=[
 [29,1480,601],[56,494,464],[84,617,560],[225,502,370],[234,530,571],[267,845,575],[269,502,445],[294,1105,384],
 [591,1627,674],[632,929,810],[640,961,826],[733,385,663],[766,1370,530],[772,837,739],[872,752,685],[884,686,122],
 [1092,421,603],[1184,461,582],[1631,550,527],[1869,841,506],[1913,1325,832],
 [2110,1587,181],[2128,973,831],[2194,668,909],[2279,1300,875],[2398,742,650],[2557,960,472],[2573,960,655]
]
POSTERS=[405,928,1834,1842,1913,2025,2315,2398,2448,2476]
POSTER=2398
def probe(path,*args):
    raw=sp.check_output(['ffprobe','-v','error',*args,'-of','json',str(path)])
    return json.loads(raw.decode('utf-8'))
def need(test,*info):
    if not test:raise RuntimeError(*info)
def inspect_boxes(path):
    atoms=[]
    with open(path,'rb') as f:
        while True:
            pos=f.tell()
            hdr=f.read(8)
            if not hdr:break
            n,kind=struct.unpack('>I4s',hdr)
            if n==1:n=struct.unpack('>Q',f.read(8))[0]
            atoms.append(kind.decode('ascii'))
            if not n:break
            need(n>=8,kind,n)
            f.seek(pos+n)
    need(atoms.index('moov')<atoms.index('mdat'),'Movie header follows picture data',atoms)
    return atoms
def describe(path,expected=2700,credits=True):
    data=probe(path,'-show_streams','-show_format')
    need(len(data['streams'])==2,'Unexpected streams',data['streams'])
    v,a=data['streams']
    want={
        'codec_name':'h264','width':1920,'height':1080,'pix_fmt':'yuv420p',
        'r_frame_rate':'60/1','avg_frame_rate':'60/1','sample_aspect_ratio':'1:1',
        'color_range':'tv','color_space':'bt709','color_transfer':'bt709','color_primaries':'bt709',
        'field_order':'progressive','nb_frames':str(expected)
    }
    wanted_audio={'codec_name':'aac','sample_rate':'48000','channels':2,'channel_layout':'stereo'}
    for stream,template in [(v,want),(a,wanted_audio)]:
        for name,value in template.items():
            need(stream.get(name)==value,name,stream.get(name),value)
        need(abs(float(stream['duration'])-expected/60.)<1e-5,'Duration mismatch',stream['duration'])
        need(abs(float(stream['start_time']))<1e-6,'Start shift',stream['start_time'])
    need(abs(float(data['format']['duration'])-expected/60.)<1e-5,'Container duration mismatch')
    packets=probe(path,'-select_streams','v:0','-show_entries','packet=pts,duration,flags')['packets']
    numer,denom=map(int,v['time_base'].split('/'))
    ticks=denom/(60*numer)
    need(ticks==int(ticks),'non-integral video clock',v['time_base'])
    pts=sorted(int(p['pts']) for p in packets)
    need(pts==[i*int(ticks) for i in range(expected)],'Irregular or missing timestamps')
    need(all(int(p['duration'])==ticks for p in packets),'Variable packet durations')
    need(int(a['duration_ts'])==expected*800,a.get('duration_ts'))
    tags=data['format']['tags']
    if credits:
        copy=(H/'public.txt').read_text(encoding='utf-8').strip()
        need(tags.get('comment','').strip().replace('\r\n','\n')==copy,'Credit copy changed')
    return dict(bytes=path.stat().st_size,sha256=digest(path),
        boxes=inspect_boxes(path),video={k:v[k] for k in (*want,'duration','start_time','time_base','bit_rate','profile')},
        audio={k:a[k] for k in (*wanted_audio,'duration','duration_ts','bit_rate','profile','start_time')},
        presentation_timestamps=len(pts),presentation_step=int(ticks),movie_tags=tags)
def captures(path,frames):
    """Decode consecutive native frames once. Video-range Rec.709 to full-range BGR."""
    select='+'.join(f'eq(n\\,{i})' for i in frames)
    vf=(f'select={select},scale=iw:ih:in_color_matrix=bt709:in_range=tv:out_range=pc:'
        'flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24')
    command=['ffmpeg',*playback_check.FORMATS,'-i',str(path),'-map','0:v:0','-an','-sn',
             '-vf',vf,'-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','pipe:1']
    p=sp.Popen(command,stdout=sp.PIPE)
    try:
        for f in frames:
            block=p.stdout.read(1920*1080*3)
            need(len(block)==1920*1080*3,'Truncated capture',f)
            yield f,np.frombuffer(block,'uint8').reshape(1080,1920,3)
        need(not p.stdout.read(1),'Extra capture')
    finally:
        p.stdout.close()
        if p.wait():raise IOError('Native decode failed')
def jpg(p,bgr,quality=97):
    opts=[int(cv.IMWRITE_JPEG_QUALITY),quality]
    if hasattr(cv,'IMWRITE_JPEG_SAMPLING_FACTOR_444'):
        opts.extend([int(cv.IMWRITE_JPEG_SAMPLING_FACTOR),int(cv.IMWRITE_JPEG_SAMPLING_FACTOR_444)])
    need(cv.imwrite(str(p),bgr,opts),'JPEG write failed',str(p))
def native_pass(path,poster=POSTER):
    import native_details
    cuts=POINTS+EXTRA
    out=H/'review'/'native'
    out.mkdir(exist_ok=True,parents=True)
    windows={}
    half=3
    for f,x,y in cuts:
        for i in range(f-half,f+half+1):windows.setdefault(i,[]).append((f,x,y))
    frames=sorted(set(windows)|set(POSTERS)|{poster}|native_details.FRAMES)
    measurements=native_details.Inspect()
    strips={}
    w,h=320,238
    for n,bgr in captures(path,frames):
        if n in native_details.FRAMES:measurements.add(n,bgr)
        if n in POSTERS or n==poster:jpg(out/f'poster-{n:04}.jpg',bgr,97)
        if n==poster:
            jpg(H/'poster.jpg',bgr,97)
            need(cv.imread(str(H/'poster.jpg')).shape==(1080,1920,3),'Unexpected poster size')
        for f,x,y in windows.get(n,[]):
            if f not in strips:strips[f]=np.full((h+22,(w+3)*(half*2+1)-3,3),34,'uint8')
            x0=int(clamp(x-w//2,0,1920-w))
            y0=int(clamp(y-h//2,0,1080-h))
            i=(n-f+half)*(w+3)
            strips[f][:h,i:i+w]=bgr[y0:y0+h,x0:x0+w]
            cv.putText(strips[f],str(n),(i+6,h+15),cv.FONT_HERSHEY_SIMPLEX,.45,(175,245,156) if f==n else (215,215,215),1,cv.LINE_AA)
            if n==f+half:
                jpg(out/f'step-{f:04}.jpg',strips.pop(f),98)
    (H/'review/points.json').write_text(json.dumps(POINTS))
    measurements.write(H/'review/native-details.json')
    return dict(frame=poster,bytes=(H/'poster.jpg').stat().st_size,sha256=digest(H/'poster.jpg'),points=POINTS)
def audit(path,visual=True):
    guard.budget(H,11)
    receipt=describe(path)
    assembly=H/'review/assembly-check.json'
    if assembly.exists():
        results=json.loads(assembly.read_text())
        if results.get('movie_sha256')==receipt['sha256']:receipt['assembly']=results
    print('VIDEO',receipt['video'],'AUDIO',receipt['audio'],flush=True)
    levels=listening.loud(listening.read_audio(path))
    print('AUDIO METER',levels,flush=True)
    need(-15.<=levels['input_i']<=-14.,'Integrated level',levels)
    need(levels['input_tp']<=-1.2,'True peak',levels)
    receipt['meter']=levels
    recap.sheet()
    taps,tracks=recap.evidence(path)
    receipt['evidence']={n:{k:sum(m['evidence']==k for m in event) for k in ('match','weak','ambiguous')} for n,event in [('contacts',taps),('music',tracks)]}
    import audio_diagnostic
    audio_diagnostic.analyze(path,H/'review/master-secondary.json')
    if visual:
        receipt['picture']=playback_check.analyze(path,'master')
        receipt['poster']=native_pass(path)
    receipt['film']='final.mp4'
    (H/'verification.json').write_text(json.dumps(receipt,indent=2,ensure_ascii=False),encoding='utf-8')
    return receipt
if __name__=='__main__':audit(H/'final.mp4')
