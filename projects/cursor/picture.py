"""Deterministic pipe encoder. Chapters are cut only on intentional boundaries.
The soundtrack is continuous across all of them. One ticket can resume any
verified chapter whose source, settings and file hashes are still intact.
"""
from media import *
from movie import Camera,LENGTH,HELD,FPS,RATE,H,W,profile
import numpy as np
from dataclasses import dataclass,asdict
from functools import lru_cache as memo
from time import perf_counter
import zlib,struct
TITLE='Cursor · Make It Jump'
AUDIO=Path('sound/score.m4a')
OUT=Path('outputs')
VIDEO_TIME=60000
STEP=VIDEO_TIME//FPS
COLOR=('scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:'
       'flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=yuv420p,'
       'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709,setsar=1')
FLAGS=('-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709')
MOV=('-movflags','+faststart+write_colr','-movie_timescale',str(VIDEO_TIME),
     '-video_track_timescale',str(VIDEO_TIME))
NO_COPY=('-map_metadata','-1','-map_chapters','-1')
SOURCE_FILES=tuple(Path(k+'.py') for k in (
    'movie','shutter','ink','stroke','point','intro','morph','letters','printhead',
    'request','transfer','source','exchange','ui','question','taller','design','focus','conditional','wetland',
    'spatter','keep','pickup','sign'))
ASSETS=tuple(Path('assets')/k for k in (
    'choreography.json','ibm.ttf','inter.ttf','onest.ttf','lapis.png','straw.png',
    'oxide.png','wet-glaze.png','letterpress-alt.png','letterpress-alt-shine.png',
    'LOCKUP_HORIZONTAL_2D_LIGHT.svg'))
RANGES=(0,593,1020,1260,1857,2034,2136,2376,2592,2700)
@dataclass(frozen=True)
class Recipe:
    tag:str
    width:int
    quality:str
    crf:str
    preset:str
    bounds:tuple
    @property
    def chapters(self):return tuple(zip(self.bounds,self.bounds[1:]))
    @property
    def height(self):return self.width*9//16
    @property
    def length(self):return self.bounds[-1]-self.bounds[0]
    @property
    def folder(self):return OUT/self.tag
    @property
    def target(self):
        return Path('final.mp4') if self.tag=='master' else Path('proofs')/(self.tag+'.mp4')
    @property
    def options(self):
        return ('-vf',COLOR,'-fps_mode','passthrough',
                '-c:v','libx264','-preset',self.preset,'-crf',self.crf,
                '-profile:v','high','-level:v','4.2','-pix_fmt','yuv420p','-tag:v','avc1',
                '-threads','3','-x264-params',
                'open-gop=0:keyint=120:min-keyint=16:scenecut=40:ref=3:bframes=2:'
                'b-adapt=1:b-pyramid=normal:aq-mode=3:aq-strength=0.82:rc-lookahead=26',
                *FLAGS,*MOV)
    @property
    def key(self):
        enc=json.dumps(['bgra60-r1',self.width,self.height,self.quality,self.options],sort_keys=True)
        return hashlib.sha256((basis()+enc).encode('utf-8')).hexdigest()
    def chapter(self,a,b):return self.folder/f'part-{a:04d}-{b:04d}.mp4'
PROOF=Recipe('pressure',1280,'proxy','16.7','fast',(1800,1857,2034,2136,2220))
PREVIEW=Recipe('preview',960,'timing','17.1','fast',RANGES)
NATIVE=Recipe('master',1920,'native','12.6','medium',RANGES)
RECIPES={s.tag:s for s in (PROOF,PREVIEW,NATIVE)}
@memo(None)
def basis():
    return sha(*(SOURCE_FILES+ASSETS))
def metadata():
    s=read('public.txt').strip().replace('\r\n','\n')
    for banned in (':\\','mixkit.co','C:/','D:/','E:/','http://localhost'):
        if banned in s:raise ValueError(('private metadata',banned))
    require('Grumplefunk' in s and 'CC BY 4.0' in s and 'June 2026' in s,'public credits')
    return s
def headers(path,seg,count):
    records=probe(path,'-show_streams','-show_format','-show_data_hash','SHA256')
    v=stream(records,'video')
    expected=dict(codec_name='h264',profile='High',level=42,width=seg.width,height=seg.height,
        codec_tag_string='avc1',pix_fmt='yuv420p',field_order='progressive',sample_aspect_ratio='1:1',
        display_aspect_ratio='16:9',r_frame_rate='60/1',avg_frame_rate='60/1',
        time_base='1/60000',start_pts=0,duration_ts=count*STEP,nb_frames=str(count),
        color_range='tv',color_space='bt709',color_primaries='bt709',color_transfer='bt709')
    bad={k:(v.get(k),value) for k,value in expected.items() if v.get(k)!=value}
    require(not bad,(str(path),bad))
    # Scan only the metadata at the head. All our files use faststart.
    with Path(path).open('rb') as f:raw=f.read(1024*320)
    moov=raw.find(b'moov')
    mdat=raw.find(b'mdat')
    where=raw.find(b'colrnclx')
    require(0<moov<where<mdat,(str(path),moov,where,mdat))
    matrix=struct.unpack_from('>HHHB',raw,where+8)
    require(matrix==(1,1,1,0),('nclx',matrix))
    require('extradata_hash' in v,'AVC configuration hash absent')
    return dict(video=v,container=records['format'],moov=moov,mdat=mdat,nclx=matrix)
def stay_valid(p,spec,a,b):
    stamp=p.with_suffix('.json')
    if not p.is_file() or not stamp.is_file():return False
    state=load(stamp)
    if state.get('key')!=spec.key or (state['a'],state['b'])!=(a,b):return False
    if state['digest']!=digest(p):return False
    head=headers(p,spec,b-a)
    return head['video']['extradata_hash']==state['extradata']
def bytes_of(a):
    view=memoryview(a)
    if not view.c_contiguous or view.itemsize!=1:raise RuntimeError('picture format')
    return view.cast('B')
def runs(values):
    out=[]
    prev,last=0,0
    for j in range(1,len(values)+1):
        if j==len(values) or values[j]!=values[j-1]:
            if j-prev>=2:out.append((prev,j))
            prev=j
    return out
def encode(cam,spec,a,b):
    path=spec.chapter(a,b)
    if stay_valid(path,spec,a,b):
        print(pulse(),spec.tag,'verified existing',a,b,flush=True)
        return load(path.with_suffix('.json'))
    temp=tmp_name(path)
    error=path.with_suffix('.log')
    argv=['ffmpeg.exe','-hide_banner','-nostdin','-nostats','-loglevel','warning','-xerror','-y',
       '-filter_threads','1','-threads','1','-f','rawvideo','-pixel_format','bgra',
       '-video_size',str(cam.w)+'x'+str(cam.h),'-framerate',str(FPS),'-i','pipe:0',
       '-an','-sn','-dn',*NO_COPY,*spec.options,str(temp)]
    first=perf_counter()
    mark=first
    raw=[]
    starts=[]
    print(pulse(),spec.tag,'chapter',a,b,'frames',b-a,flush=True)
    with error.open('wb') as err:
        proc=subprocess.Popen(argv,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=err,
            creationflags=NO_WINDOW,bufsize=2**20)
        held=None
        try:
            for f in range(a,b):
                if f%53==0:pulse()
                started=perf_counter()
                if f<HELD:
                    pic=cam.photo(f)
                else:
                    if held is None:held=cam.photo(HELD).copy()
                    pic=held
                data=bytes_of(pic)
                raw.append('%08x'%zlib.crc32(data))
                require(proc.stdin.write(data)==data.nbytes,'short pipe write')
                t=perf_counter()
                starts.append(round(t-started,5))
                if t-mark>42.:
                    mark=t
                    print(pulse(),spec.tag,'at',f,'mean',round((f-a+1)/(t-first),2),'fps',flush=True)
            proc.stdin.close()
            result=proc.wait(timeout=180)
            require(result==0,(result,error.read_text(errors='replace')[-1600:]))
        except BaseException as ex:
            if proc.poll() is None:proc.kill()
            proc.wait()
            detail=error.read_text(errors='replace')[-1600:]
            if detail:print(detail,flush=True)
            raise
    secs=round(perf_counter()-first,3)
    head=headers(temp,spec,b-a)
    seal(temp,path)
    state=dict(a=a,b=b,key=spec.key,seconds=secs,fps=round((b-a)/secs,3),
        extradata=head['video']['extradata_hash'],nclx=head['nclx'],
        digest=digest(path),raw_crc=raw,latency=starts,
        stationary=[[a+i,a+j] for i,j in runs(raw)])
    save(path.with_suffix('.json'),state)
    print(pulse(),spec.tag,'saved',a,b,'fps',state['fps'],'bytes',state['digest']['bytes'],flush=True)
    return state
def make_score(seg):
    if seg.length==LENGTH:
        audio=load('proofs/aac-check.json')
        require(audio['encoded']==digest(AUDIO) and audio['source']==digest('sound/mix.wav'),'Rebuild AAC')
        return AUDIO
    # Short proofs get exact source sample cuts without a seek into an AAC packet.
    target=seg.folder/'excerpt.m4a'
    a,b=seg.bounds[0]*800,seg.bounds[-1]*800
    ff('-y','-i','sound/mix.wav','-vn',*NO_COPY,
       '-af',f'atrim=start_sample={a}:end_sample={b},asetpts=PTS-STARTPTS',
       '-c:a','aac','-profile:a','aac_low','-aac_coder','twoloop','-b:a','256k',
       '-threads','1','-ar','48000','-ac','2','-movie_timescale','48000',target)
    return target
def concat(seg):
    score=make_score(seg)
    listing=seg.folder/'pictures.ffconcat'
    files=['ffconcat version 1.0']
    for a,b in seg.chapters:
        path=seg.chapter(a,b)
        files.extend((f"file '{path.name}'",f'duration {(b-a)/FPS:.12f}'))
    listing.write_text('\n'.join(files)+'\n',encoding='ascii')
    tmp=tmp_name(seg.target)
    ff('-y','-f','concat','-safe','0','-auto_convert','0','-i',listing,'-i',score,
       '-map','0:v:0','-map','1:a:0',*NO_COPY,'-c','copy',*FLAGS,
       '-metadata','title='+TITLE,'-metadata','comment='+metadata(),*MOV,tmp)
    return tmp
def verify_mux(path,seg,parts):
    global_time=perf_counter()
    data=headers(path,seg,seg.length)
    info=probe(path)
    require(len(info['streams'])==2,'stream count')
    audio=stream(info,'audio')
    for k,v in dict(codec_name='aac',profile='LC',channels=2,sample_rate='48000',
                    time_base='1/48000',start_pts=0,duration_ts=seg.length*800).items():
        require(audio.get(k)==v,('audio',k,audio.get(k),v))
    meta=info['format']['tags']
    require(meta.get('title')==TITLE,('title',meta.get('title')))
    require(meta.get('comment','').replace('\r\n','\n')==metadata(),'muxed credits')
    require(abs(float(info['format']['duration'])-seg.length/FPS)<.000001,'duration')
    video=packets(path,'v',True)
    require(len(video)==seg.length,'frame packets')
    require(sorted(r['pts'] for r in video)==list(range(0,seg.length*STEP,STEP)),'video PTS')
    require(all(r['dts']==video[0]['dts']+i*STEP and r['duration']==STEP for i,r in enumerate(video)),'video DTS')
    sps=data['video']['extradata_hash']
    joins=[]
    raw=[]
    for part in parts:
        a,b=part['a'],part['b']
        offset=a-seg.bounds[0]
        require(part['extradata']==sps,('parameter set',a,sps,part['extradata']))
        pk=packets(seg.chapter(a,b),'v',True)
        require(compare_packets(video[offset:offset+b-a],pk),('video data',a,b))
        require(video[offset]['flags'].startswith('K') and video[offset]['pts']==offset*STEP,('random access',a))
        for i,k in enumerate(pk):
            require(k['pts']+offset*STEP==video[offset+i]['pts'] and
                    k['dts']+offset*STEP==video[offset+i]['dts'],('timing',a,i))
        joins.append(dict(frame=a,pts=video[offset]['pts'],dts=video[offset]['dts'],packets=len(pk),all_payloads_match=True))
        raw.extend(part['raw_crc'])
        pulse()
    score=AUDIO if seg.length==LENGTH else seg.folder/'excerpt.m4a'
    require(compare_packets(packets(path,'a',True),packets(score,'a',True)),'AAC data')
    duplicates=[[a+seg.bounds[0],b+seg.bounds[0]] for a,b in runs(raw)]
    if seg.length==LENGTH:require(duplicates[-1]==[HELD,LENGTH],('hold',duplicates[-3:]))
    result=dict(metadata=meta,duration=seg.length/FPS,nclx=data['nclx'],moov=data['moov'],mdat=data['mdat'],
        sps=sps,video_packets=len(video),presentation_step=STEP,decoded_order_step=STEP,
        time_base='1/60000',joins=joins,music_packets_match=True,unbroken_source_holds=duplicates,
        unique_raw_checksums=len(set(raw)),mux_check_seconds=round(perf_counter()-global_time,2))
    return result
def produce(seg,inherit=False):
    gated()
    pulse()
    seg.folder.mkdir(parents=True,exist_ok=True)
    metadata()
    t0=perf_counter()
    start=now()
    cam=Camera(seg.width,seg.quality)
    cached={}
    if inherit:
        import revision
        prior,cached=revision.source(seg)
        prior['trial']=revision.trial()
    parts=[cached[(a,b)] if (a,b) in cached else encode(cam,seg,a,b) for a,b in seg.chapters]
    print(pulse(),seg.tag,'assembling',flush=True)
    tmp=concat(seg)
    evidence=verify_mux(tmp,seg,parts)
    seal(tmp,seg.target)
    job=dict(recipe=asdict(seg),key=seg.key,started=start,finished=now(),seconds=round(perf_counter()-t0,2),
             checksum=digest(seg.target),mux=evidence)
    if inherit:job['prior_edition']=prior
    save(seg.folder/'assembly.json',job)
    print(pulse(),seg.tag,job['checksum'],'raw',evidence['unique_raw_checksums'],flush=True)
    return job
def describe():
    print('Basis',basis(),'credit bytes',len(metadata().encode('utf-8')))
    print([(a,b,sum(profile(f)[1] for f in range(a,b))) for a,b in NATIVE.chapters])
    for s in RECIPES.values():
        print(s.tag,s.width,s.height,s.bounds,s.length,s.key)
if __name__=="__main__":describe()
