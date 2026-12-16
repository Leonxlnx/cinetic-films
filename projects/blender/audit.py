"""Independent acceptance check of the actual MP4 and the frame manifest.

The mux is never rewritten here. Acceptance requires a complete decode, a
packet-for-packet match to the signed picture stream, a 48 kHz stereo stream
with the correct presentation window, and the specified delivery levels.
"""
from pathlib import Path
import math,sys,os,json,argparse,subprocess,re,hashlib,time,struct,statistics,collections
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent));sys.path.insert(0,str(P/'studio'))
import guard
guard.gentle()
import numpy as np
from render import info,entry,signature,utc
import assemble as A
import mix as M
import direction as D

def boxes(path):
    atoms=[]
    with open(path,'rb') as src:
        cursor=0
        while cursor<path.stat().st_size:
            src.seek(cursor)
            n,name=struct.unpack('>I4s',src.read(8))
            if n==1:n=struct.unpack('>Q',src.read(8))[0]
            if n==0:n=path.stat().st_size-cursor
            if n<8 or n>path.stat().st_size-cursor:raise ValueError((n,cursor,name))
            atoms.append(dict(type=name.decode('ascii'),offset=cursor,size=n))
            cursor+=n
    names=[a['type'] for a in atoms]
    if names.index('moov')>=names.index('mdat'):raise ValueError('moov follows mdat')
    return atoms

def metadata(path):
    cmd=['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(path)]
    data=json.loads(subprocess.check_output(cmd))
    A.require([x['codec_type'] for x in data['streams']],['video','audio'],'stream layout')
    A.require(data['format']['tags']['title'],'Aperture','title')
    note=data['format']['tags']['comment']
    if not all(word in note for word in ('Monolithic','Nihilore','https://creativecommons.org/licenses/by/4.0/')):
        raise ValueError('Missing music identification')
    return data

def audio(data,path,count,delivery):
    stream=data['streams'][1]
    requirements=dict(codec_name='aac',profile='LC',sample_rate='48000',channels=2,
                      channel_layout='stereo',time_base='1/48000',start_pts=0)
    for k,target in requirements.items():A.require(stream[k],target,k)
    samples=count*800
    A.require(int(stream['duration_ts']),samples,'audio presentation length')
    signal=M.decoded(path)
    tail=len(signal)-samples
    if not 0<=tail<1024:raise ValueError(('AAC padding',tail))
    visible=signal[:samples]
    if not np.all(np.isfinite(visible)):raise ValueError('Non-finite audio')
    rms=np.sqrt(np.mean(visible.astype('f8')**2,axis=0))
    corr=float(np.corrcoef(visible.T)[0,1])
    if not -.95<corr<.995 or np.min(rms)<.003:raise ValueError((corr,rms))
    levels=M.measure(path)
    M.print_levels('Decoded',levels)
    if delivery and (levels['input_tp']>-1.2 or not -15<=levels['input_i']<=-14):
        raise ValueError(levels)
    ends=np.max(np.abs(visible[[0,1,-2,-1]]),axis=1)
    return dict(presentation_samples=samples,decoded_samples=len(signal),trailing_codec_samples=tail,
                channels_correlation=round(corr,6),sample_peaks_at_start_end=ends.tolist(),
                rms_dbfs=np.round(20*np.log10(rms),3).tolist(),levels=levels)

def walk(path,W,H,count,folder):
    """Scan 100% of frames. Quantiles and differences use a 4x4 luma lattice."""
    cmd=['ffmpeg','-hide_banner','-v','error','-xerror','-err_detect','explode',
         '-nostdin','-threads','2','-i',str(path),'-map','0:v:0','-an','-sn','-dn',
         '-pix_fmt','yuv420p','-fps_mode','passthrough','-f','rawvideo','pipe:1']
    stride=W*H*3//2
    exact=[]
    plate=None
    flat=[]
    rows=[]
    for_check=hashlib.sha256()
    t0=time.perf_counter()
    with subprocess.Popen(cmd,stdout=subprocess.PIPE,bufsize=2**20) as pipe:
        for i in range(count):
            if i%150==0:guard.budget(P,10)
            block=pipe.stdout.read(stride)
            if len(block)!=stride:raise EOFError(f'Frame {i}: {len(block)} bytes')
            if i%180==0:
                print(i,'decoded',round(time.perf_counter()-t0,1),'sec',flush=True)
            a=np.frombuffer(block,np.uint8,count=W*H).reshape(H,W)[1::4,1::4].astype('i2')
            if plate is None:j=0.
            else:
                j=np.mean(np.abs(a-plate))
                if j<.002 and block==prev:exact.append(i)
            avg,dev=float(a.mean()),float(a.std())
            hist=np.cumsum(np.bincount(a.flatten(),minlength=256))
            lo,hi=np.searchsorted(hist,[a.size*.005,a.size*.995]).tolist()
            shadow=float(hist[16])/a.size
            highlight=1-float(hist[234])/a.size
            if dev<.2:flat.append(i)
            rows.append([i,round(avg,3),round(dev,3),lo,hi,
                         round(shadow,6),round(highlight,6),round(float(j),4)])
            # A digest over unaltered Y,U,V planes can be checked on the master.
            for_check.update(block)
            plate=a;prev=block
        if pipe.stdout.read(1):raise ValueError('Unexpected trailing picture')
        A.require(pipe.wait(),0,'decoder status')
    trace_path=folder/'picture-luma.csv'
    with open(trace_path,'w',encoding='utf-8',newline='') as out:
        out.write('frame,mean_y,std_y,low_y,high_y,black,white,mean_absolute_delta\n')
        for row in rows:out.write(','.join(map(str,row))+'\n')
    ranked=sorted(rows,key=lambda x:-x[-1])
    D.load()
    changes=set(D.REGISTRY)
    candidates=[dict(frame=i,mean_absolute_delta=j,registered=i in changes,
                      section=D.find(i).action) for i,*_,j in ranked[:35]]
    print('Repeated full frames',len(exact),exact[:12],'flat',flat[:15])
    print('Largest picture changes',[x['frame'] for x in candidates[:20]])
    # A quiet credit or a held control can be a planned hold. Keep this visible.
    return dict(command=cmd,count=count,seconds=round(time.perf_counter()-t0,2),
                decoded_sha256=for_check.hexdigest(),identical_to_previous=exact,
                nearly_uniform=flat,largest_changes=candidates,
                luma_trace_file=trace_path.name,trace_sha256=signature(trace_path),
                mean_y_range=[min(r[1] for r in rows),max(r[1] for r in rows)],
                max_white=max(r[6] for r in rows),max_black=max(r[5] for r in rows))

def contacts(movie,path,delivery):
    expected=json.loads(path.read_text(encoding='utf-8-sig'))
    if expected!=sorted(expected,key=lambda x:x['frame']):raise ValueError('Unsorted sync')
    evidence=dict(collections.Counter(e['evidence'] for e in expected))
    if delivery:
        x=M.decoded(movie)[:2160000]
        events=M.S.design().events
        check=M.sync(x,events)
        A.require(expected,check,'direct contact recheck')
    return dict(filename=path.name,count=len(expected),evidence=evidence,
                sources_rechecked=delivery,
                largest_offset_ms=max(abs(v['delay_ms']) for v in expected if v['delay_ms'] is not None),
                sha256=signature(path))

def audit(name='aperture',trial=0,width=1920,review=False):
    guard.budget(P,10)
    take=entry(name)
    delivery=not trial
    n=trial or 2700
    if delivery and width!=1920:raise ValueError('A master must be 1920 pixels across')
    folder=P/'proofs'/take
    movie=P/'final.mp4' if delivery and not review else folder/'cut.mp4'
    picture=P/'frames'/take/f'0000-{n:04d}.mp4'
    mix=json.loads((folder/'mix.json').read_text(encoding='utf-8-sig'))
    original=json.loads(picture.with_suffix('.json').read_text(encoding='utf-8-sig'))
    report=dict(start=utc(),name=name,file=movie.name,bytes=movie.stat().st_size,
                sha256=signature(movie),atoms=boxes(movie),streams=metadata(movie))
    A.require(report['sha256'],mix['sha256'],'mux checksum')
    A.require(original['sha256'],signature(picture),'assembled picture')
    timeline,packets=A.inspect(movie,0,n,width)
    digest=A.hash_table(packets)
    A.require(digest,original['packets_digest'],'video as muxed')
    A.require(timeline,original['timing'],'mux timing')
    actual_seconds=float(report['streams']['format']['duration'])
    if abs(actual_seconds-n/60.)>1e-5:raise ValueError(actual_seconds)
    report.update(timeline=timeline,packets_digest=digest,video_packets_checked=len(packets))
    report['program']=audio(report['streams'],movie,n,delivery)
    report['contacts']=contacts(movie,(P if delivery and not review else folder)/'matches.json',delivery)
    report['decode']=walk(movie,width,width*9//16,n,folder)
    report['ended']=utc()
    out=folder/'verification.json'
    out.write_text(json.dumps(report,indent=2))
    print(report['contacts'])
    print(movie.name,report['bytes'],'bytes',report['sha256'])
    print('Wrote',out)

if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('name',nargs='?',default='aperture')
    q.add_argument('--trial',type=int,default=0,help='Length of short joined trial in frames')
    q.add_argument('--width',type=int,default=1920)
    q.add_argument('--review',action='store_true',help='Audit an alternate native reel in its own folder')
    audit(**vars(q.parse_args()))

