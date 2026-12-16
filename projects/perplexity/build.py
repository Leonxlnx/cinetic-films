"""Resumable native-60 assembly for Before It Pops. Local gate required.

Entry points are sequence, preview and master. "plan" prints the cuts and
does not initialize the graphic stage, decode any sound or encode video.
"""
from machine import *
from media import *
from studio import require_gate
import numpy as np
import soundfile as sf
from dataclasses import dataclass,asdict
import argparse,time,sys,os,zlib
import film

@dataclass(frozen=True)
class Plan:
    key:str
    width:int
    quality:int
    preset:str
    crf:float
    edges:tuple
    file:str
    @property
    def height(self):return self.width*9//16
    @property
    def count(self):return self.edges[-1]-self.edges[0]
    @property
    def root(self):return CACHE/self.key
    @property
    def output(self):return P/self.file
PLANS={
 'sequence':Plan('sequence',1152,1,'veryfast',16.9,(468,879),'preview/sequence.mp4'),
 'preview':Plan('preview',960,0,'veryfast',17.2,(0,608,1186,1862,2326,2700),'preview/preview.mp4'),
 'master':Plan('master',1920,2,'fast',15.8,(0,254,608,1028,1387,1862,2326,2700),'final.mp4'),
}
COMMON=('machine.py','paper.py','rim.py','frame.py','film.py','studio.py','lens.py','optics.glsl','ui.py',
        'assets/hankengrotesk.ttf','assets/perplexity-symbol-offwhite.svg',
        'assets/perplexity-wordmark-offwhite.svg')
SCENE_FILES={
 0:('opening.py','orb.glsl'),
 254:('answer.py','opening.py','orb.glsl'),
 608:('wetprint.py','answer.py','opening.py','membrane.glsl'),
 800:('computer.py','wetprint.py','membrane.glsl','study.glsl'),
 1186:('study.py','study.glsl','computer.py'),
 1862:('return_to_subject.py','study.py','computer.py','opening.py','finale.py','spray.py','orb.glsl'),
 2326:('finale.py','opening.py','orb.glsl','spray.py','spray.vert','spray.frag'),
}
MUSIC_FILES=('arrange.py','soundtrack.py','taps.py','sounds/stellar.mp3',*['ref/cache/'+x+'.wav' for x in ('cave','sink','deep','drop','liq')])

def picture_signature(plan,a,b):
    files=list(COMMON)
    starts=list(SCENE_FILES)+[film.END]
    for f,g in zip(starts,starts[1:]):
        if f<b and g>a:files.extend(SCENE_FILES[f])
    record=dict(plan=asdict(plan),first=a,last=b-1,source=digest(files),command=encoder(plan,b-a,'output.mp4'))
    record['command'][0]=version()
    return json.loads(json.dumps(record))
def elapsed_clock(s):return '%d:%02d'%(int(s)//60,int(s)%60)
def encoder(plan,count,destination):
    # The source raster is full-range R'G'B'A. Explicitly transform luma
    # and chroma to BT.709 limited-range video before the encoder. Apply
    # the same declarations to the stream and MP4 sample entry.
    tune='open-gop=0:bframes=2:b-adapt=1:scenecut=40:keyint=120:min-keyint=19:aq-mode=3:aq-strength=0.82'
    cmd=[FFMPEG,'-hide_banner','-nostdin','-y','-loglevel','error','-filter_threads','1',
         '-f','rawvideo','-pixel_format','rgba','-video_size',f'{plan.width}x{plan.height}',
         '-framerate','60','-i','pipe:0','-map','0:v:0','-map_metadata','-1','-an','-sn',
         '-vf',PIXEL_FILTER,'-c:v','libx264','-preset',plan.preset,'-crf',str(plan.crf),
         '-profile:v','high','-level:v','4.2','-threads:v','3','-x264-params',tune,
         '-maxrate','39M','-bufsize','40M','-pix_fmt','yuv420p','-fps_mode','passthrough',
         '-frames:v',str(count),'-chroma_sample_location','left',*TRACK_INFO,*MP4,str(destination)]
    return cmd

def one_chapter(rd,plan,a,b,force=False):
    path=plan.root/f'f{a:04d}-{b-1:04d}.mp4'
    stamp=path.with_suffix('.json')
    detail=picture_signature(plan,a,b)
    if path.is_file() and stamp.is_file() and not force:
        old=json.loads(stamp.read_text(encoding='utf-8'))
        if detail==old['fingerprint'] and file_sha(path)==old['sha256']:
            try:
                probe_data=clip_info(path,plan.width,b-a)
                print(heartbeat(),'Reusing verified chapter',path.name,flush=True)
                return path,probe_data['video']['extradata_hash']
            except (ValueError,AssertionError,sp.CalledProcessError) as err:
                print('Cache check failed',path.name,str(err)[:256],flush=True)
    in_progress=path.with_suffix('.working.mp4')
    cmd=encoder(plan,b-a,in_progress)
    print(heartbeat(),plan.key,f'{a:04d}–{b-1:04d}',flush=True)
    log=path.with_suffix('.ffmpeg.txt')
    start=last=time.perf_counter()
    signatures=[]
    last_i=a
    with log.open('wb') as stream:
        enc=sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.DEVNULL,stderr=stream,creationflags=HIDDEN)
        try:
            for i in range(a,b):
                frame=rd.compose(i)
                assert frame.dtype==np.uint8 and frame.shape==(plan.height,plan.width,4)
                view=memoryview(np.ascontiguousarray(frame)).cast('B')
                signatures.append(zlib.crc32(view))
                n=enc.stdin.write(view)
                if n!=view.nbytes:raise OSError(f'Bad pipe length {n}/{view.nbytes}')
                now=time.perf_counter()
                if now-last>=22 or i+1==b or (i==a+23):
                    done=i+1-a
                    print(heartbeat(),'position',i,'of',b-1,'elapsed',elapsed_clock(now-start),
                          'interval fps',round((i+1-last_i)/max(1.e-3,now-last),2),
                          'average',round(done/max(1.e-3,now-start),2),flush=True)
                    last_i=i+1
                    last=now
            enc.stdin.close()
            status=enc.wait()
            if status:raise RuntimeError(f'Chapter encoder returned {status}. Check {log.name}.')
        except BaseException:
            if enc.poll() is None:
                try:enc.stdin.close()
                except OSError:pass
                try:enc.wait(timeout=12)
                except sp.TimeoutExpired:
                    enc.terminate()
                    enc.wait()
            raise
    if log.stat().st_size:
        raise RuntimeError(log.read_text(encoding='utf-8',errors='replace')[-2048:])
    data=clip_info(in_progress,plan.width,b-a)
    time_map=timing(in_progress,b-a)
    in_progress.replace(path)
    raw_stills=[]
    begin=a
    for pos,d in enumerate(signatures):
        if pos and d!=signatures[pos-1]:
            if a+pos-begin>1:raw_stills.append([begin,a+pos-1])
            begin=a+pos
    if b-begin>1:raw_stills.append([begin,b-1])
    print('Exact held source intervals',raw_stills,flush=True)
    result=dict(raw_stills=raw_stills,fingerprint=detail,sha256=file_sha(path),seconds=round(time.perf_counter()-start,3),
                size=path.stat().st_size,extradata=data['video']['extradata_hash'],timing=time_map)
    jsonfile(stamp,result)
    return path,result['extradata']

def sound(plan,force=False):
    import soundtrack as music
    path=P/'sounds/master.wav'
    stamp=CACHE/'audio.json'
    fingerprint=dict(profile=SCORE,source=digest(MUSIC_FILES))
    valid=False
    if not force and path.is_file() and stamp.is_file():
        saved=json.loads(stamp.read_text(encoding='utf-8'))
        valid=saved['mix']==fingerprint and saved['sha256']==file_sha(path)
    if not valid:
        music.write_mix(SCORE)
        jsonfile(stamp,dict(mix=fingerprint,sha256=file_sha(path)))
    else:
        music.write_cues(SCORE)
    head=sf.info(path)
    assert head.channels==2 and head.samplerate==RATE and head.frames==45*RATE
    if plan.edges[0]==0 and plan.count==2700:return path
    small=plan.root/'excerpt.wav'
    i=plan.edges[0]*800
    x,sr=sf.read(path,dtype='float32',start=i,frames=plan.count*800)
    n=music.samples(.072)
    x[:n]*=music.arrange.soft(n)[:,None]
    x[-n:]*=music.arrange.soft(n)[::-1,None]
    sf.write(small,x,sr,subtype='PCM_24')
    return small

def mux(plan,parts,track):
    listing=plan.root/'video.ffconcat'
    lines=['ffconcat version 1.0']
    for start,n,file in parts:
        lines.extend([f"file '{file.name}'",f'duration {n/60:.9f}'])
    listing.write_text('\n'.join(lines)+'\n',encoding='ascii')
    credits=(P/'public.txt').read_text(encoding='utf-8-sig').strip()
    temp=plan.output.with_suffix('.candidate.mp4')
    cmd=[FFMPEG,'-hide_banner','-nostdin','-y','-loglevel','error','-filter_threads','1',
         '-f','concat','-safe','1','-auto_convert','0','-i',listing,'-i',track,
         '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
         '-c:v','copy',*TRACK_INFO,'-c:a','aac','-b:a','256k','-ac','2','-ar','48000',
         '-threads:a','1','-disposition:v','default','-disposition:a','default',
         '-metadata','title='+TITLE,'-metadata','comment='+credits,
         '-metadata:s:v:0','handler_name=Picture','-metadata:s:a:0','handler_name=Stereo',*MP4,temp]
    try:
        log=run(cmd).stderr.decode('utf-8','replace')
        if log.strip():raise RuntimeError(log[-2048:])
    except sp.CalledProcessError as e:
        print(e.stderr.decode('utf-8','replace')[-2048:],flush=True)
        raise
    audio_video=clip_info(temp,plan.width,plan.count,audio=True)
    report=timing(temp,plan.count,parts)
    report.update(file_atoms(temp))
    report.update(vui=codec_tags(temp))
    tags=audio_video['format']['tags']
    assert tags['comment']==credits and tags['title']==TITLE
    report.update(decoding=strict(temp))
    temp.replace(plan.output)
    info=dict(filename=plan.file,bytes=plan.output.stat().st_size,sha256=file_sha(plan.output),
              rate=int(audio_video['audio']['bit_rate']),utc=heartbeat(),
              presentation=report)
    jsonfile(plan.root/'package.json',info)
    print(heartbeat(),'Verified',plan.file,info['bytes'],info['sha256'],flush=True)
    return info

def make(plan,fresh=False):
    require_gate()
    start=time.monotonic()
    print(heartbeat(),version(),plan.key,plan.width,plan.count,flush=True)
    plan.root.mkdir(exist_ok=True,parents=True)
    plan.output.parent.mkdir(exist_ok=True,parents=True)
    track=sound(plan,force=fresh)
    pieces=[]
    headers=set()
    rd=film.Render(plan.width,plan.quality)
    try:
        for a,b in zip(plan.edges,plan.edges[1:]):
            part,h=one_chapter(rd,plan,a,b,fresh)
            pieces.append((a-plan.edges[0],b-a,part))
            headers.add(h)
            if len(headers)!=1:raise RuntimeError('Inconsistent AVC parameter sets')
    finally:
        rd.close()
    info=mux(plan,pieces,track)
    import verify
    verify.check(plan)
    print('Total package time',elapsed_clock(time.monotonic()-start),flush=True)
    return info
if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument('stage',choices=['plan',*PLANS])
    parser.add_argument('--fresh',action='store_true')
    a=parser.parse_args()
    if a.stage=='plan':
        for name,val in PLANS.items():print(name,val,flush=True)
    else:
        make(PLANS[a.stage],a.fresh)
