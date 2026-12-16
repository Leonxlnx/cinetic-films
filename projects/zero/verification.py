"""Independent delivery checks and exact native still extraction.

The Cinetic reviewer supplies editorial samples, strips, scene changes and
cue timing. This independent pass checks the container and actual SPS,
every decoded timestamp, recovery joins, seeking and the complete hold.
"""
from pathlib import Path
import math,sys,struct,json,hashlib,subprocess,re,shutil,time
from collections import Counter
from fractions import Fraction
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import cv2 as cv
cv.setNumThreads(1)
import numpy as np
from motion import LENGTH,STILL,FPS
from render import inspect,packet,ffmpeg,digest,TITLE,PROFILES
from soundtrack import evidence,measure,N,SR

REVIEW=P/'review'
KIT=P.parents[1]/'cinetic-studio'/'scripts'

class Bits:
    def __init__(self,data):
        self.data=data
        self.i=0
    def read(self,n=1):
        a=0
        for _ in range(n):
            x=self.i
            a=a*2+((self.data[x>>3]>>(7-(x&7)))&1)
            self.i+=1
        return a
    def unsigned(self):
        zeros=0
        while self.read()==0:
            zeros+=1
            if zeros>31:raise ValueError('Malformed SPS')
        return (1<<zeros)-1+self.read(zeros)
    def signed(self):
        n=self.unsigned()
        return (n+1)//2 if n&1 else -(n//2)

def sps_details(nal):
    if (nal[0]&31)!=7:raise ValueError('Missing sequence parameter set')
    rbsp=nal[1:].replace(b'\x00\x00\x03',b'\x00\x00')
    b=Bits(rbsp)
    profile=b.read(8);flags=b.read(8);level=b.read(8)
    info={'profile_idc':profile,'level_idc':level,'sps_id':b.unsigned()}
    if profile in (100,110,122,244,44,83,86,118,128,138,139,134,135):
        chroma=b.unsigned();info['chroma_format_idc']=chroma
        if chroma==3:b.read()
        info['bits_luma']=8+b.unsigned()
        info['bits_chroma']=8+b.unsigned()
        b.read()
        if b.read():
            for i in range(8 if chroma!=3 else 12):
                if not b.read():continue
                last=nxt=8
                for _ in range(16 if i<6 else 64):
                    if nxt:nxt=(last+b.signed()+256)%256
                    last=nxt if nxt else last
    b.unsigned()
    ordering=b.unsigned()
    if ordering==0:b.unsigned()
    elif ordering==1:
        b.read();b.signed();b.signed()
        for _ in range(b.unsigned()):b.signed()
    info['max_refs']=b.unsigned()
    b.read()
    w=b.unsigned()+1;h=b.unsigned()+1
    frame_only=b.read()
    info['frame_mbs_only_flag']=frame_only
    if not frame_only:b.read()
    b.read()
    crop=[b.unsigned() for _ in range(4)] if b.read() else [0]*4
    info['display_size']=[16*w-2*(crop[0]+crop[1]),(16*h-2*(crop[2]+crop[3]))*(2-frame_only)]
    if not b.read():raise ValueError('Missing VUI')
    if b.read():
        sar=b.read(8)
        if sar==255:info['sar']=[b.read(16),b.read(16)]
        elif sar==1:info['sar']=[1,1]
        else:info['sar_idc']=sar
    if b.read():b.read()
    if not b.read():raise ValueError('Missing video signal type')
    info['video_format']=b.read(3)
    info['full_range']=b.read()
    if not b.read():raise ValueError('Missing AVC color description')
    info['nclx']=[b.read(8),b.read(8),b.read(8)]
    return info

def read_box(moov,tag):
    pos=moov.find(tag)
    if pos<4:raise ValueError(f'Missing {tag!r} in moov')
    count=struct.unpack_from('>I',moov,pos-4)[0]
    if not 8<count<=len(moov)+8:raise ValueError(f'Malformed {tag!r}')
    return moov[pos+4:pos-4+count]

def container(movie,expected):
    order=[]
    metadata=None
    with movie.open('rb') as f:
        total=movie.stat().st_size
        while f.tell()<total:
            pos=f.tell()
            n,typ=struct.unpack('>I4s',f.read(8))
            if n==1:n=struct.unpack('>Q',f.read(8))[0]
            if n==0:n=total-pos
            if not 8<=n<=total-pos:raise ValueError('Unbounded MP4 box')
            order.append(typ.decode('ascii'))
            if typ==b'moov':
                if n>32*1024**2:raise ValueError('Unusually large movie header')
                metadata=f.read(n-(f.tell()-pos))
            f.seek(pos+n)
    assert metadata and order.index('moov')<order.index('mdat')
    color=read_box(metadata,b'colr')
    assert color[:4]==b'nclx'
    tag=list(struct.unpack_from('>HHHB',color,4))
    tag[-1]>>=7
    if tag!=[1,1,1,0]:raise ValueError(('container colour',tag))
    avcc=read_box(metadata,b'avcC')
    assert avcc[0]==1 and (avcc[5]&31)>=1
    sz=struct.unpack_from('>H',avcc,6)[0]
    data=sps_details(avcc[8:8+sz])
    required={'profile_idc':100,'chroma_format_idc':1,'bits_luma':8,'bits_chroma':8,
              'frame_mbs_only_flag':1,'display_size':list(expected),'full_range':0,'nclx':[1,1,1]}
    for k,value in required.items():
        if data.get(k)!=value:raise ValueError(('SPS',k,data.get(k),value))
    assert data.get('sar',[1,1])==[1,1]
    return dict(order=order,faststart=True,nclx=tag,sps=data)

def timestamps(movie,n,rate,cutpoints):
    items=packet(['ffprobe','-v','error','-select_streams','v:0','-show_packets',
        '-show_entries','packet=pts,dts,duration,flags','-of','json',str(movie)])['packets']
    assert len(items)==n
    ticks=60000//rate
    pts=sorted(int(row['pts']) for row in items)
    dts=[int(row['dts']) for row in items]
    assert pts==list(range(0,n*ticks,ticks))
    assert dts==list(range(dts[0],dts[0]+n*ticks,ticks))
    assert all(int(row['duration'])==ticks for row in items)
    points=sorted(int(row['pts'])//ticks for row in items if 'K' in row['flags'])
    if any(k not in points for k in cutpoints):raise ValueError(('Broken join',cutpoints,points))
    return dict(count=n,ticks=ticks,uniform_pts=True,uniform_dts=True,keys=points,joins=cutpoints)

def strict(movie,start=0.):
    return ffmpeg('error')+['-xerror','-err_detect','explode','-ss',f'{start:.9f}','-i',str(movie)]

def yuvout():
    return ['-map','0:v:0','-an','-sn','-dn','-pix_fmt','yuv420p','-fps_mode','passthrough',
            '-c:v','rawvideo','-threads:v','1']

def crc(movie,seek=0.,count=0):
    cmd=strict(movie,seek)+yuvout()
    if count:cmd+=['-frames:v',str(count)]
    raw=subprocess.run(cmd+['-f','framecrc','pipe:1'],check=True,capture_output=True)
    if raw.stderr:raise ValueError(raw.stderr.decode('utf8','replace')[-1300:])
    lines=[line.strip() for line in raw.stdout.decode().splitlines() if line.strip() and not line.startswith('#')]
    return [tuple(x.strip() for x in line.split(',')[:6]) for line in lines]

def identical(values):
    runs=[]
    start=0
    for i in range(1,len(values)+1):
        if i<len(values) and values[i]==values[start]:continue
        if i-start>=3:runs.append([start,i-1])
        start=i
    return runs

def decoded(movie,n,rate,size,seekpoints):
    guard.budget(P,10)
    data=crc(movie)
    assert len(data)==n,('decoded',len(data),n)
    assert all(int(x[1])==i and int(x[2])==i and int(x[3])==1 for i,x in enumerate(data)),data[:4]
    assert all(int(x[4])==size[0]*size[1]*3//2 for x in data)
    hashes=[row[5] for row in data]
    compare=[]
    for k in sorted(set(seekpoints)):
        if not 0<=k<n:continue
        where=k/rate
        checks=crc(movie,where,min(3,n-k))
        hits=[q[5] for q in checks]
        if hits!=hashes[k:k+len(hits)] or not hits:
            # Seek an exact second, then decode forward. This also distinguishes
            # microsecond rounding at a fractional frame from an open GOP.
            start=k//rate
            local=k-start*rate
            checks=crc(movie,start,local+min(3,n-k))
            hits=[q[5] for q in checks[local:]]
            if not hits or hits!=hashes[k:k+len(hits)]:
                raise ValueError(f'Decoded seek does not agree at {k}')
            compare.append(dict(frame=k,mode='from integer second',agreements=len(hits)))
        else:compare.append(dict(frame=k,mode='direct',agreements=len(hits)))
    result=dict(decoded=len(hashes),uniform_decode=True,seek=compare,
                identical_runs=identical(hashes),same_adjacent=sum(i==j for i,j in zip(hashes,hashes[1:])))
    print('strict',n,'decoded,',len(compare),'seek checks, runs',result['identical_runs'][:12],flush=True)
    return result

def poster(movie,k,out,rate=60):
    """Only re-encode the requested decoded film frame, without embellishment."""
    guard.budget(P,10)
    seconds=k//rate
    offset=k-rate*seconds
    vf=(f"select='eq(n,{offset})',scale=iw:ih:in_color_matrix=bt709:in_range=tv:"
        "out_range=pc:flags=bicubic+accurate_rnd+full_chroma_int,format=bgr24")
    data=subprocess.run(strict(movie,seconds)+['-an','-map','0:v:0','-vf',vf,'-frames:v','1',
                         '-pix_fmt','bgr24','-threads:v','1','-f','rawvideo','pipe:1'],capture_output=True,check=True)
    buf=np.frombuffer(data.stdout,np.uint8)
    if len(buf)!=1920*1080*3:raise ValueError('A poster must come from the full-size master')
    image=buf.reshape((1080,1920,3))
    if not cv.imwrite(str(out),image,[cv.IMWRITE_JPEG_QUALITY,97,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444]):
        raise IOError(out)
    return dict(frame=k,raw_bgr24_sha256=hashlib.sha256(buf).hexdigest(),
                file_sha256=digest(out),bytes=out.stat().st_size)

def hold(movie,rate,size):
    """Check all luma samples of the complete mark, including the corners."""
    width,height=size
    first=math.ceil(STILL*rate/FPS)
    start=first//rate
    skip=first-start*rate
    n=45*rate-first
    xmargin=round(800*width/1920);ymargin=round(440*height/1080)
    command=strict(movie,start)+['-map','0:v:0','-an','-vf',f"select='gte(n,{skip})',extractplanes=y",
              '-fps_mode','passthrough','-pix_fmt','gray','-threads:v','1','-f','rawvideo','pipe:1']
    outside=[];bounds=[];change=[]
    initial=None
    proc=subprocess.Popen(command,stdout=subprocess.PIPE)
    try:
        for i in range(n):
            data=proc.stdout.read(width*height)
            if len(data)!=width*height:raise ValueError(f'Incomplete hold at {first+i}')
            luma=np.frombuffer(data,np.uint8).reshape((height,width))
            dark=(luma<154).astype(np.uint8)
            box=cv.boundingRect(dark)
            bounds.append(box)
            region=luma[ymargin:-ymargin,xmargin:-xmargin]
            if initial is None:initial=region.copy()
            change.append(cv.mean(cv.absdiff(region,initial))[0])
            outside.append(min(int(luma[:ymargin].min()),int(luma[-ymargin:].min()),
                               int(luma[:, :xmargin].min()),int(luma[:, -xmargin:].min())))
        if proc.stdout.read(1):raise ValueError('Overlength hold')
        assert proc.wait(timeout=45)==0
    finally:
        if proc.poll() is None:proc.terminate();proc.wait()
    assert min(outside)>=225,('corner',min(outside))
    centers=[(x+.5*w-width*.5,y+.5*h-height*.5) for x,y,w,h in bounds]
    err=max(max(abs(x),abs(y)) for x,y in centers)
    if err>1.:raise ValueError(('Logo centering',err))
    assert max(change)<2.8
    return dict(first=first,last=first+n-1,locked_seconds=n/rate,
                union_xywh=list(bounds[0]),bounds_variants=len(set(bounds)),
                center_error_px=err,mean_luma_extreme=max(change),min_background_y=min(outside))

def documents(movie,summary,delivery=True):
    info=inspect(movie)
    streams=info['streams']
    assert len(streams)==2
    v=next(t for t in streams if t['codec_type']=='video')
    a=next(t for t in streams if t['codec_type']=='audio')
    metadata=info['format']['tags']
    assert metadata['title']==TITLE
    public=(P/'public.txt').read_text(encoding='utf8').strip()
    if metadata.get('comment','').replace('\r\n','\n')!=public:raise ValueError('Public attribution differs')
    recipe=summary['recipe'];rate=recipe['rate']
    step=FPS//rate
    size=(recipe['width'],recipe['width']*9//16)
    n=(summary['stop']-summary['start'])//step
    if delivery:
        assert rate==60 and size==(1920,1080) and n==2700
        assert movie.stat().st_size<85*(1024**2)
    assert (int(v['width']),int(v['height']))==size
    assert int(v['nb_frames'])==n
    assert all(abs(float(item['start_time']))<1e-6 for item in streams)
    assert abs(float(v['duration'])-n/rate)<.00001
    assert abs(float(a['duration'])-n/rate)<(.00001 if delivery else .00101)
    assert abs(float(info['format']['duration'])-n/rate)<(.00001 if delivery else .00101)
    assert v['codec_name']=='h264' and v['profile']=='High' and v['pix_fmt']=='yuv420p'
    assert v['sample_aspect_ratio']=='1:1' and v['field_order']=='progressive'
    assert Fraction(v['avg_frame_rate'])==Fraction(v['r_frame_rate'])==rate
    assert v['color_space']==v['color_transfer']==v['color_primaries']=='bt709' and v['color_range']=='tv'
    assert a['codec_name']=='aac' and int(a['sample_rate'])==48000 and int(a['channels'])==2
    assert a['channel_layout']=='stereo' and 215000<int(a['bit_rate'])<280000
    if digest(movie)!=summary['sha256']:raise ValueError('File changed since render')
    starts=[(item['start']-summary['start'])//step for item in summary['parts']]
    points=[*starts,*[max(0,k-1) for k in starts[1:]],n-1]
    if delivery:points.extend([431,801,948,1009,1316,1710,2010,2038,2118,2470,2587])
    checks=dict(filename=movie.name,bytes=movie.stat().st_size,sha256=digest(movie),
                streams=streams,title=metadata['title'],attribution_exact=True,
                container=container(movie,size),packets=timestamps(movie,n,rate,starts))
    checks['pictures']=decoded(movie,n,rate,size,points)
    if summary['start']==0 and summary['stop']==LENGTH:
        checks['hold']=hold(movie,rate,size)
    return checks


def save_json(path,data):
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf8')
    return path

def audio_checks(movie,summary,whole):
    """Check decoded program audio and its actual timeline, separately from
    the per-take evidence. A music match cannot confirm an individual cue."""
    from render import AUDIO
    from soundtrack import lufs,checker,dbfs
    import soundfile as sf
    guard.budget(P,10)
    step=SR//FPS
    first=summary['start'];last=summary['stop']
    length=(last-first)*step
    assert summary['score']==digest(AUDIO)
    meter=measure(movie)
    args=strict(movie)+['-map','0:a:0','-vn','-sn','-dn','-ac','2','-ar',str(SR),
                        '-f','f32le','pipe:1']
    p=subprocess.run(args,capture_output=True,check=True)
    if p.stderr:raise ValueError(p.stderr.decode('utf8','replace')[-1000:])
    data=np.frombuffer(p.stdout,dtype='<f4').reshape(-1,2)
    extra=len(data)-length
    assert 0<=extra<1024,('Audio samples',len(data),length)
    data=data[:length]
    assert np.isfinite(data).all()
    ref,sr=sf.read(AUDIO,start=first*step,frames=length,dtype='float32')
    assert sr==SR and ref.shape==data.shape
    find_hit=checker(KIT/'stage.py')
    positions=[i['start'] for i in summary['parts']]
    probes=[(k-first)*step for k in positions]
    probes.extend([length//2,length-round(.25*SR)])
    estimates=[]
    for p in sorted(set(probes)):
        p=max(round(.106*SR),p)
        a,b=p-round(.096*SR),min(p+round(.237*SR),len(ref))
        contact=find_hit(data,ref[a:b],p/SR,(p-a)/SR,search=.054)
        estimates.append({'source_frame':first+round(p/step),**contact})
        if abs(contact['delay_ms'])>.18 or contact['correlation']<.89:
            raise ValueError(('Audio to picture offset',p,contact))
    mono=data.mean(axis=1)
    jump=round(.18*SR)
    full=len(data)//jump*jump
    stereo_rms=(data[:full].reshape(-1,jump,2)**2).mean(axis=(1,2))
    mono_rms=(mono[:full].reshape(-1,jump)**2).mean(axis=1)
    valid=stereo_rms>1.e-6
    cancellation=10.*np.log10(np.maximum(mono_rms[valid],1.e-9)/stereo_rms[valid])
    account=dict(meter=meter,covered_samples=length,padding_samples=extra,
                 folded_lufs=float(lufs(mono)),weakest_180ms_fold_db=float(cancellation.min()),
                 median_fold_db=float(np.median(cancellation)),
                 end_20ms_peak=dbfs(np.max(abs(data[-960:]))),
                 end_1ms_peak=dbfs(np.max(abs(data[-48:]))),
                 program_sync=estimates)
    print('stereo',meter,'mono',round(account['folded_lufs'],2),
          'weakest fold',round(account['weakest_180ms_fold_db'],2),'dB',flush=True)
    if whole:
        assert -15.<=meter['input_i']<=-14.,meter
        assert meter['input_tp']<=-1.2,meter
        assert account['end_1ms_peak']<-34.
    return account

def compact_timeline(summary,dest):
    """Keep edits on the first review picture showing the intended beat."""
    from milestones import EDIT
    rate=summary['recipe']['rate']
    step=FPS//rate
    if step==1:return P/'edit.json'
    result=[]
    for item,nxt in zip(EDIT,EDIT[1:]+[dict(frame=LENGTH)]):
        a,b=math.ceil(item['frame']/step),math.ceil(nxt['frame']/step)
        assert a<b
        q={**item,'frame':a}
        for key in ('sample','readable'):
            if key in q:q[key]=min(b-1,max(a,math.ceil(item[key]/step)))
        result.append(q)
    return save_json(dest/'review-edit.json',result)

def editorial(movie,summary,name,cues):
    """Use the local production reviewer for onset, pixel and cadence sheets."""
    from milestones import contacts
    import os
    recipe=summary['recipe']
    width=recipe['width'];height=width*9//16
    first=summary['start'];last=summary['stop']
    whole=first==0 and last==LENGTH
    native=whole and recipe['level']=='native'
    guard.budget(P,10)
    rate=recipe['rate'];stride=FPS//rate
    out=REVIEW/(name+'-report')
    out.mkdir(exist_ok=True,parents=True)
    flags=['--out',str(out),'--fps',str(rate),'--size',f'{width}x{height}',
           '--seconds',str((last-first)/FPS),'--web','--max-peak',str(-1.2 if whole else 0.),
           '--strict-cadence','--width',str(244 if native else 212),
           '--radius',str(5 if native else 4)]
    if cues is not None:flags.extend(['--cues',str(cues)])
    if whole:
        edit=compact_timeline(summary,out)
        flags.extend(['--launch','--edit',str(edit),'--html','--auto'])
    points=[0,26,61,128,245,376,431,518,596,643,670,801,948,1009,1182,1192,1219,1274,
            1297,1306,1316,1329,1358,1365,1416,1498,1650,1710,1796,1855,1874,1884,2001,2118,
            2193,2353,2399,2470,2526,2587]
    if whole and not native:points=points[2::3]+[1192,1316,1884,2470,2587]
    targets=sorted({math.ceil((f-first)/stride) for f in points if first<=f<last})
    if targets:flags+=['--frame',*[str(x) for x in targets]]
    for frame,x,y in contacts():
        if first<=frame<last:
            k=math.ceil((frame-first)/stride)
            flags.extend(['--detail',str(k),str(round(x*width/1920)),str(round(y*height/1080))])
    cmd=[sys.executable,'-B','-X','utf8',str(KIT/'review.py'),str(movie),*flags]
    env={**os.environ,'TEMP':str(P/'render'),'TMP':str(P/'render')}
    p=subprocess.run(cmd,capture_output=True,env=env)
    trace=p.stdout.decode('utf8','replace')+p.stderr.decode('utf8','replace')
    (out/'run.log').write_text(trace,encoding='utf8')
    print(trace[-930:],flush=True)
    report=out/'report.json'
    if report.exists():
        doc=json.loads(report.read_text(encoding='utf8'))
        print('review',name,doc.get('errors'),doc.get('edit',{}).get('questions'),flush=True)
    if p.returncode:raise ValueError('Check '+str(out/'run.log'))
    return report

def validate(movie,name,run_review=True,poster_at=None):
    """Produce private, reproducible evidence for exactly this mp4."""
    if not re.fullmatch(r'[A-Za-z0-9_-]+',name):raise ValueError(name)
    summary=json.loads((REVIEW/(name+'-build.json')).read_text(encoding='utf8'))
    native=summary['profile']=='master'
    whole=summary['start']==0 and summary['stop']==LENGTH
    out=REVIEW/(name+'-verification.json')
    checks=documents(movie,summary,delivery=native)
    save_json(out,checks)
    checks['audio']=audio_checks(movie,summary,whole)
    save_json(out,checks)
    cues=P/'matches.json' if native else REVIEW/(name+'-sync.json')
    contacts=evidence(movie,KIT/'stage.py',cues,summary['start'],summary['stop'],summary['recipe']['rate'])
    if native:
        base=json.loads((P/'cues.json').read_text(encoding='utf8'))
        assert [{k:z[k] for k in ('frame','action')} for z in contacts]==base
    report=Counter(item['evidence'] for item in contacts)
    checks['direct_evidence']=dict(report)
    save_json(out,checks)
    sampled={}
    if run_review:
        report_path=editorial(movie,summary,name,cues if contacts else None)
        checks['review']=report_path.relative_to(P).as_posix()
        from time_scan import scan
        scan(movie,name,summary)
        from fidelity import assess
        readings=assess(movie,name,summary)
        checks['pixel_samples']=len(readings)
        sampled={r['frame']:r['decoded_bgr24_sha256'] for r in readings}
    if native and poster_at is not None:
        if not 0<=poster_at<LENGTH:raise ValueError('Bad poster frame')
        checks['poster']=poster(movie,poster_at,P/'poster.jpg')
        # An independently selected frame from the full decode must agree
        # with the exact source image selected by the seek-based cover.
        if poster_at in sampled:
            if checks['poster']['raw_bgr24_sha256']!=sampled[poster_at]:
                raise ValueError('Poster position differs from full linear decode')
            checks['poster']['matches_full_decode']=True
    save_json(out,checks)
    print(movie.name,checks['bytes'],'bytes',checks['sha256'],flush=True)
    return checks
