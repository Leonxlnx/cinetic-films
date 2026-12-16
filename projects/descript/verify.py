"""Independent delivery checks for The Count-In, using the final container."""
from render import *
from reading import Witness,TW,TH
import contact_sheet
from press import cv2,PLUM,CANVAS,rgb
import struct
from itertools import groupby

POSTER_FRAME=1234

def top_boxes(path):
    boxes={}
    with path.open('rb') as f:
        n=path.stat().st_size
        at=0
        while at<n:
            f.seek(at)
            length,kind=struct.unpack('>I4s',f.read(8))
            if length==1:length=struct.unpack('>Q',f.read(8))[0]
            if length==0:length=n-at
            assert length>=8 and at+length<=n,(at,length,n)
            boxes[kind.decode('ascii')]=(at,length)
            at+=length
        assert at==n
        assert boxes['moov'][0]<boxes['mdat'][0]
        at,n=boxes['moov']
        f.seek(at);moov=f.read(n)
    return boxes,moov

def headers(moov):
    idx=moov.index(b'colrnclx')
    colors=struct.unpack('>HHHB',moov[idx+8:idx+15])
    assert colors[:3]==(1,1,1) and colors[3]&128==0,colors
    offset=moov.index(b'avcC')
    size=struct.unpack_from('>I',moov,offset-4)[0]
    avcc=moov[offset+4:offset-4+size]
    assert avcc[0]==1 and avcc[1]==100
    width=(avcc[4]&3)+1
    pos=6
    table={}
    for kind in (7,8):
        if kind==7:n=avcc[5]&31
        else:n=avcc[pos];pos+=1
        table[kind]=[]
        for _ in range(n):
            length=struct.unpack_from('>H',avcc,pos)[0];pos+=2
            table[kind].append(avcc[pos:pos+length]);pos+=length
        assert table[kind] and table[kind][0][0]&31==kind
    return colors,width,table

def coded_units(payload,width):
    result=[]
    cursor=0
    while cursor<len(payload):
        size=int.from_bytes(payload[cursor:cursor+width],'big')
        cursor+=width
        assert size>0 and cursor+size<=len(payload)
        data=payload[cursor:cursor+size]
        result.append((data[0]&31,data))
        cursor+=size
    assert cursor==len(payload)
    return result

def packets(job):
    path=job.output
    cmd=['ffprobe','-v','error','-threads','1','-show_packets','-show_entries',
          'packet=codec_type,pts,dts,duration,size,pos,flags','-of','json',str(path)]
    data=json.loads(sp.check_output(cmd))['packets']
    v=[s for s in data if s['codec_type']=='video']
    a=[s for s in data if s['codec_type']=='audio']
    assert len(v)==job.n
    keys=[]
    for i,x in enumerate(v):
        assert int(x['pts'])==int(x['dts'])==i*UNIT and int(x['duration'])==UNIT,(i,x)
        if 'K' in x['flags']:keys.append(i)
    for x,y in zip(a,a[1:]):
        assert x['pts']==x['dts'] and x['pts']+x['duration']==y['pts']
    assert a[0]['pts'] in (-1024,0)
    assert a[-1]['pts']+a[-1]['duration']==job.n*SPF
    assert sum(x['duration'] for x in a if x['pts']>=0)==job.n*SPF
    expected={f-job.a for f in (*job.points[:-1],*FORCE) if job.a<=f<job.b}
    assert expected<=set(keys),sorted(expected-set(keys))
    return v,a,keys

def parameter_check(job,v,keys):
    path=job.output
    boxes,moov=top_boxes(path)
    colors,width,table=headers(moov)
    seen=[]
    with path.open('rb') as f:
        for i in keys:
            f.seek(int(v[i]['pos']))
            raw=f.read(int(v[i]['size']))
            parts=coded_units(raw,width)
            types=[k for k,d in parts]
            assert 5 in types,(i,types)
            for k,blob in parts:
                if k in (7,8):assert blob in table[k],(i,k)
            if set((7,8))<=set(types):seen.append(i)
    return dict(top_boxes=boxes,nclx=colors,
                parameter_hashes={k:[hashlib.sha256(d).hexdigest() for d in arr]
                           for k,arr in table.items()},
                random_access_frames=keys,inline_parameters=seen,
                all_in_band_sets_equal_to_avcc=True)

def read_crc(lines):
    found=[]
    for line in lines.splitlines():
        if line.startswith('#') or ',' not in line:continue
        row=[s.strip() for s in line.split(',')]
        assert int(row[0])==0 and len(row)>5
        found.append(dict(pts=int(row[2]),duration=int(row[3]),
                          bytes=int(row[4]),crc=row[5]))
    return found
def decode_cmd(job,frame=0):
    args=FF+['-threads','1','-err_detect','explode']
    if frame:args+=['-ss',f'{frame/FPS:.9f}']
    return args+['-i',str(job.output)]
def seek_crc(job,f):
    args=decode_cmd(job,f)+['-map','0:v','-frames:v','1','-pix_fmt','yuv420p',
                           '-threads:v','1','-f','framecrc','pipe:1']
    rows=read_crc(sp.check_output(args,encoding='utf-8'))
    assert len(rows)==1
    return rows[0]['crc']
def grab(job,f):
    assert job.a<=f<job.b
    args=decode_cmd(job,f-job.a)+['-map','0:v:0','-frames:v','1',
         '-vf','scale=iw:ih:in_color_matrix=bt709:in_range=limited:out_range=full:flags=spline+accurate_rnd+full_chroma_int',
         '-pix_fmt','bgr24','-threads:v','1','-f','rawvideo','pipe:1']
    data=sp.check_output(args)
    return np.frombuffer(data,'uint8').reshape(job.height,job.width,3)
def poster(job,f=POSTER_FRAME):
    name=ROOT/'poster.jpg' if job.name=='native' else PROOF/(job.name+'-poster.jpg')
    pic=grab(job,f)
    options=[cv2.IMWRITE_JPEG_QUALITY,98]
    if hasattr(cv2,'IMWRITE_JPEG_SAMPLING_FACTOR_444'):
        options.extend([cv2.IMWRITE_JPEG_SAMPLING_FACTOR,cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    assert cv2.imwrite(str(name),pic,options)
    return dict(frame=f,file=name.name,sha256=digest(name),bytes=name.stat().st_size)

def runs(codes,start=0,threshold=2):
    out=[]
    i=start
    for value,group in groupby(codes):
        n=sum(1 for _ in group)
        if n>=threshold:out.append([i,i+n-1,n])
        i+=n
    return out

def stream(job):
    # This one strict decode supplies full-resolution temporal fingerprints
    # and a second mobile-resolution picture for reading, contrast and lamps.
    target=job.cache/'decoded.framecrc'
    head,detail,extra=contact_sheet.native_filter(job)
    prints=contact_sheet.Frames(job)
    filters=(head+';'
            f'[small]scale={TW}:{TH}:in_color_matrix=bt709:in_range=limited:out_range=full:'
             'flags=area,format=bgr24[out]'+detail)
    args=decode_cmd(job)+['-filter_complex',filters,
        '-map','[unit]','-fps_mode','passthrough','-pix_fmt','yuv420p','-threads:v','1',
        '-f','framecrc',str(target),
        '-map','[out]','-fps_mode','passthrough','-pix_fmt','bgr24','-threads:v','1',
        '-f','rawvideo','pipe:1',*extra]
    witness=Witness(job)
    size=TW*TH*3
    previous=None
    deltas=[]
    before=time.perf_counter()
    proc=sp.Popen(args,stdout=sp.PIPE,bufsize=2*size)
    try:
        for f in range(job.a,job.b):
            if f%240==0:guard.budget(ROOT,10)
            frame=proc.stdout.read(size)
            if len(frame)!=size:raise RuntimeError(('Short decode',f,len(frame)))
            image=np.frombuffer(frame,'uint8').reshape(TH,TW,3)
            if previous is not None:
                difference=cv2.absdiff(image,previous)
                deltas.append(round(sum(cv2.mean(difference))/3,5))
            previous=image
            witness.observe(f,image)
            prints.take(f,image)
        assert not proc.stdout.read(1)
        if proc.wait()!=0:raise RuntimeError('Strict decode was not clean')
    except BaseException:
        if proc.poll() is None:proc.kill();proc.wait()
        raise
    checks=witness.finish()
    checks['contact_prints']=prints.finish(deltas)
    if job.name=='native':checks['loupes']=contact_sheet.verify_crop()
    print('Strict decode and mute checks',checks,round(time.perf_counter()-before,1),'sec',flush=True)
    full=read_crc(target.read_text(encoding='ascii'))
    assert len(full)==job.n
    for i,row in enumerate(full):
        assert row['pts']==i and row['duration']==1 and row['bytes']==job.width*job.height*3//2,(i,row)
    return [s['crc'] for s in full],deltas,checks

def measure_title(job,crc):
    if job.b<cut.END_LOCK:return None
    samples=crc[cut.END_LOCK-job.a:]
    assert len(samples)==LENGTH-cut.END_LOCK
    lock=grab(job,cut.END_LOCK)
    end=grab(job,LENGTH-1)
    delta=cv2.absdiff(lock,end)
    field=np.asarray(rgb(CANVAS)[::-1],dtype='int16')
    mark=np.max(np.abs(lock.astype('int16')-field),axis=2)>90
    y,x=np.where(mark)
    left,right=int(x.min()),int(x.max()+1)
    top,bottom=int(y.min()),int(y.max()+1)
    dx=(left+right-job.width)/2.
    dy=(top+bottom-job.height)/2.
    assert max(abs(dx),abs(dy))<=1.5,(dx,dy)
    from press import layer,draw,WHITE,pixels
    import ending
    s,c=layer(job.width,job.height)
    c.translate(job.width/2.,job.height/2.)
    c.scale(job.width/1920.,job.width/1920.)
    draw(c,ending.BRAND_LAYER.path,WHITE)
    expected=pixels(s.makeImageSnapshot())[:,:,3]>105
    safe=cv2.dilate(expected.astype('uint8'),np.ones((5,5),'uint8'))>0
    assert not np.any(mark & ~safe)
    union=float(np.sum(mark | expected))
    overlap=float(np.sum(mark & expected))/union
    assert overlap>.973,overlap
    parts=cv2.connectedComponents(mark.astype('uint8'))[0]-1
    assert parts==cv2.connectedComponents(expected.astype('uint8'))[0]-1
    paper=np.median(lock[0:40,0:40].reshape(-1,3),axis=0)
    assert np.abs(field-paper).max()<=4
    return dict(start=cut.END_LOCK,positions=len(samples),unique_decoded_frames=len(set(samples)),
                max_channel_delta=int(delta.max()),mean_channel_delta=round(float(delta.mean()),7),
                ink_bounds=[left,top,right,bottom],offset=[dx,dy],paper=paper[::-1].astype(int).tolist(),
                ink_iou=round(overlap,6),components=parts,no_stray_marks=True)

def check_audio(job):
    if job.n==LENGTH:
        import evidence
        full=evidence.analyze(job.output,strict=job.name=='native')
        return dict(samples=full['program_samples'],mix=full['full_mix'],mono=full['mono'],
                    hits=full['direct_counts'],same_word_checks=full['word_tests'])
    # For the short scored optical test compare its full decoded audio
    # against the corresponding section of the exact stereo mix.
    import evidence
    from scipy.signal import correlate
    out=evidence.decoded(job.output)[:job.n*SPF].mean(axis=1)
    take,rate=sf.read(MIX,start=job.a*SPF,stop=job.b*SPF,dtype='float32')
    source=take.mean(axis=1)
    assert rate==SR and len(out)==len(source)
    result=correlate(out,source,mode='full',method='fft')
    lag=int(np.argmax(result))-(len(source)-1)
    correlation=float(np.corrcoef(source,out)[0,1])
    assert lag==0 and correlation>=.97,(lag,correlation)
    return dict(samples=len(out),offset=lag,correlation=round(correlation,6))

def verify(job,record=None):
    if record is None:record=json.loads((PROOF/(job.name+'-production.json')).read_text(encoding='utf-8'))
    path=job.output
    assert digest(path)==record['sha256']
    info=verify_mux(path,job)
    vf,af,keys=packets(job)
    container=parameter_check(job,vf,keys)
    source=[code for part in record['chapters'] for code in part['source_crc32']]
    assert len(source)==job.n
    crc,deltas,checks=stream(job)
    for i in keys:
        assert seek_crc(job,i)==crc[i],('Seek mismatch',i)
    title=measure_title(job,crc)
    if title:print('Signature',title,flush=True)
    audio=check_audio(job)
    pic=poster(job)
    audit=dict(file=path.name,sha256=record['sha256'],bytes=record['bytes'],
        frames=job.n,fps=FPS,seconds=job.n/FPS,width=job.width,height=job.height,
        exact_pts_and_dts=True,video_start=vf[0]['pts'],
        audio_priming=abs(min(0,af[0]['pts'])),
        strict_decoded_frames=len(crc),independent_seek_crc_matches=len(keys),
        container=container,decoded_titles=title,
        source_holds=runs(source,job.a,6),delivery_holds=runs(crc,job.a,6),
        voice_and_music=audio,mute_checks=checks,poster=pic,
        video={k:info['streams'][0].get(k) for k in ('codec_name','profile','pix_fmt','r_frame_rate',
           'avg_frame_rate','time_base','sample_aspect_ratio','field_order','color_primaries',
           'color_space','color_transfer','color_range','bit_rate','start_time','duration')},
        audio={k:info['streams'][1].get(k) for k in ('codec_name','profile','sample_rate','channels',
                                               'channel_layout','bit_rate','start_time','duration')})
    dump(PROOF/(job.name+'-cadence.json'),dict(crc=crc,mobile_mean_differences=deltas))
    dump(PROOF/(job.name+'-verified.json'),audit)
    if title:
        assert len(set(source[cut.END_LOCK-job.a:]))==1
        assert title['unique_decoded_frames']==1,title
    print(job.name,'passed',job.n,'positions,',len(keys),'independent seeks,',
          len(container['inline_parameters']),'inline header copies',flush=True)
    return audit

if __name__=='__main__':verify(JOBS[sys.argv[1]])
