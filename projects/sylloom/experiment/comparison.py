"""Private scored A/B. The approved materials are opened read-only.

The only changed pictures are 2199 through 2428. Both versions use the
same source edit, same presentation clock and same contact frames.
"""
from premise import *
from poses import measure,raster
from camera import Photo,motion_spec
from timing import sm,SPF,R
import subprocess,zlib,sys

BEGIN=1992
END=2487
COUNT=END-BEGIN
assert COUNT==495
FIRST=VOID-BEGIN
SECOND=LIVE-BEGIN
TRIM=COUNT*SPF
WIDE=(1920,1080)
SMALL=(640,180)

class Version:
    def __init__(self,mode):
        self.mode=mode
        self.memo={}
        self.data,self.surface,self.c=raster(W*2)
        self.phases=0
    def shoot(self,k):
        assert VOID<=k<NEXT
        j=(k-VOID)%N
        if k>=LIVE:
            material=self.memo.pop(j)
            self.phases+=1
            return np.frombuffer(zlib.decompress(material),np.uint8).reshape((H,W,4))
        whole=None
        amount=0.
        for dt,w in motion_spec(k):
            play(self.c,j+dt,self.mode)
            current=cv2.resize(self.data,WIDE,interpolation=cv2.INTER_AREA)
            if whole is None:whole=current
            else:cv2.addWeighted(whole,amount/(amount+w),current,w/(amount+w),0,dst=whole)
            amount+=w
        assert whole.shape==(H,W,4) and whole.flags.c_contiguous
        self.memo[j]=zlib.compress(whole,1)
        return whole

def command(file,dims,repetitions,title):
    width,height=dims
    edge=288
    af=(f'atrim=start_sample={BEGIN*SPF}:end_sample={END*SPF},asetpts=PTS-STARTPTS,'
        f'afade=t=in:ss=0:ns={edge},afade=t=out:ss={TRIM-edge}:ns={edge}')
    if repetitions>1:af+=f',aloop=loop={repetitions-1}:size={TRIM},asetpts=N/SR/TB'
    vf=('scale=iw:ih:flags=lanczos+accurate_rnd:in_range=full:out_color_matrix=bt709:out_range=tv,'
        'format=yuv420p,setsar=1,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
    keys=sorted({n*COUNT+offset for n in range(repetitions)for offset in (0,FIRST,SECOND,SECOND+N)})
    comment=(PROJECT/'public.txt').read_text('utf-8-sig').strip()
    return ['ffmpeg','-hide_banner','-nostdin','-v','error','-y','-filter_threads','1',
        '-threads','1','-f','rawvideo','-pixel_format','bgra','-video_size',f'{width}x{height}',
        '-framerate','60','-i','pipe:0','-threads','1','-i',str(PROJECT/'cache'/'program.wav'),
        '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-vf',vf,'-af',af,
        '-c:v','libx264','-preset','veryfast','-crf','14' if repetitions>1 else '12',
        '-profile:v','high','-pix_fmt','yuv420p','-r','60','-video_track_timescale','60000',
        '-x264-params','threads=3:lookahead-threads=1:force-cfr=1:keyint=120:min-keyint=10',
        '-threads:v','3','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709',
        '-color_range','tv','-force_key_frames',','.join(str(k/60)for k in keys),
        '-c:a','aac','-b:a','256k','-ac','2','-ar','48000','-threads:a','1',
        '-metadata','title='+title,'-metadata','comment='+comment,
        '-movflags','+faststart+write_colr',str(file)]

def encode(path,dims,rep,title,sequence):
    pipe=subprocess.Popen(command(path,dims,rep,title),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
        creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    count=0
    try:
        for image in sequence:
            if count%120==0:
                guard.budget(EX,10)
                print(path.name,count,flush=True)
            data=memoryview(image).cast('B')
            assert len(data)==dims[0]*dims[1]*4
            if pipe.stdin.write(data)!=len(data):raise IOError('short picture')
            count+=1
        pipe.stdin.close()
        if pipe.wait():raise RuntimeError('ffmpeg failed')
        assert count==COUNT*rep
    except BaseException:
        if pipe.poll() is None:pipe.kill()
        pipe.wait()
        raise

def sequence(mode,monitor):
    original=Photo(W,'final')
    before={}
    small={}
    for k in range(BEGIN,END):
        image=original.shoot(k)
        if not VOID<=k<NEXT:before[k]=zlib.compress(image,1)
        small[k]=zlib.compress(cv2.resize(image,(320,180),interpolation=cv2.INTER_AREA),1)
        yield image
    assert original.decoded_replays==N and not original.memo
    del original
    candidate=Version(mode)
    for k in range(BEGIN,END):
        if VOID<=k<NEXT:image=candidate.shoot(k)
        else:image=np.frombuffer(zlib.decompress(before.pop(k)),np.uint8).reshape(H,W,4)
        right=cv2.resize(image,(320,180),interpolation=cv2.INTER_AREA)
        left=np.frombuffer(zlib.decompress(small.pop(k)),np.uint8).reshape(180,320,4)
        if not VOID<=k<NEXT:assert np.array_equal(left,right)
        monitor.append(zlib.compress(np.concatenate((left,right),axis=1),1))
        yield image
    assert not before and not small and not candidate.memo and candidate.phases==N

def pulse_control(mode,shots):
    # The chosen variant remains on the right, with an ink-only take on
    # the left. Both share even the local colors and letter contours.
    pressure=Version(PRESS)
    for k,data in enumerate(shots,BEGIN):
        image=np.frombuffer(zlib.decompress(data),np.uint8).reshape((180,640,4))
        if VOID<=k<NEXT:
            current=pressure.shoot(k)
            left=cv2.resize(current,(320,180),interpolation=cv2.INTER_AREA)
            yield np.concatenate((left,image[:,320:]),1)
        else:yield image
    assert not pressure.memo and pressure.phases==N

def verify(path,dims,rep,control=False):
    info=json.loads(subprocess.check_output(['ffprobe','-v','error','-threads','1','-show_streams','-of','json',str(path)]))
    v,a=info['streams']
    count=COUNT*rep
    assert int(v['nb_frames'])==count and v['avg_frame_rate']=='60/1'
    assert (int(v['width']),int(v['height']))==dims
    assert [v[k]for k in ('color_space','color_transfer','color_primaries','color_range')]==['bt709','bt709','bt709','tv']
    assert all(float(s['duration'])==count/60 and float(s['start_time'])==0 for s in (v,a))
    assert int(a['sample_rate'])==R and a['channels']==2
    base=['ffmpeg','-hide_banner','-v','error','-xerror','-err_detect','explode',
        '-threads','1','-filter_threads','1','-i',str(path)]
    x=np.frombuffer(subprocess.check_output(base+['-vn','-f','f32le','pipe:1']),np.float32).reshape(-1,2)[:count*SPF]
    assert len(x)==count*SPF
    zeros=[]
    for j in range(rep):
        start=j*TRIM+sm(76)-BEGIN*SPF
        stop=j*TRIM+sm(80)-BEGIN*SPF
        roi=x[start+2400:stop-2400]
        attack=x[stop:stop+4800]
        assert np.max(abs(roi))<.0002 and np.max(abs(attack))>.1
        zeros.append(dict(start=start,stop=stop,interior_peak=float(np.max(abs(roi))),
            return_peak=float(np.max(abs(attack)))))
    if rep==2:
        compare=float(np.corrcoef(x[:TRIM].ravel(),x[TRIM:].ravel())[0,1])
        assert compare>.99
    else:compare=None
    vf='scale=320:180:flags=area,format=gray' if rep==2 else 'format=gray'
    width=320 if rep==2 else 640
    dec=np.frombuffer(subprocess.check_output(base+['-an','-vf',vf,'-threads','1','-f','rawvideo','pipe:1']),np.uint8)
    planes=dec.reshape(count,180,width)
    performances={}
    if rep==1 and not control:
        # Exact 320-wide decoded color samples, left A, right B.
        selected=[0,5,12,23,29,43,58,66,79,86,98,111]
        how='+'.join(f'eq(n\\,{SECOND+i})'for i in selected)
        vf='select='+how+',format=bgr24'
        buf=subprocess.check_output(base+['-an','-vf',vf,'-fps_mode','passthrough',
            '-threads','1','-f','rawvideo','pipe:1'])
        contact=np.frombuffer(buf,np.uint8).reshape(len(selected),180,width,3)
        rows=[np.concatenate((a[:,:320],np.full((180,4,3),(43,21,31),np.uint8),a[:,320:]),1)
            for a in contact]
        for j in range(2):
            fp=EX/f'decoded{j+1}.png'
            a=np.vstack([np.pad(q,((0,3),(0,0),(0,0)),constant_values=31)for q in rows[j*6:j*6+6]])
            assert cv2.imwrite(str(fp),a)
        subprocess.check_call(base+['-vn','-ar','24000','-t',str(COUNT/60),'-y',str(EX/'proof-audio.wav')])
    if rep==2:pairs=(planes[:COUNT],planes[COUNT:])
    else:pairs=(planes[:,:,:320],planes[:,:,320:])
    for name,p in zip(('Pressure'if control else 'A','B'),pairs):
        left=p[FIRST:FIRST+N]
        right=p[SECOND:SECOND+N]
        pos=[cv2.GaussianBlur(row,(0,0),3.).astype(np.float32)for row in right]
        res=measure(pos)
        res.update(mean_replay_error=round(float(np.mean(abs(left.astype(np.float32)-right))),4))
        performances[name]=res
    return dict(file=path.name,bytes=path.stat().st_size,sha256=sha(path),size=dims,frames=count,
        seconds=count/60,fps=60,stereo_sample_rate=R,source_program_correlation=compare,
        silence=zeros,motion=performances)

def demo(mode):
    check()
    assert mode in [INKED,LOOP,*ALTS]
    a=EX/'A-then-B.mp4'
    b=EX/'phones-A-left-B-right.mp4'
    shots=[]
    encode(a,WIDE,2,'Sylloom private study. Approved then '+mode,sequence(mode,shots))
    encode(b,SMALL,1,'Sylloom private study. Left approved, right '+mode,(zlib.decompress(k) for k in shots))
    alt=EX/'phones-pressure-left-silk-right.mp4'
    if mode==SILK:
        encode(alt,SMALL,1,'Sylloom private study. Left pressure, right silk',pulse_control(mode,shots))
    report=dict(mode=mode,first_frame=BEGIN,end_exclusive=END,bar_length_frames=N,
        held_frames=[VOID,LIVE],seconds_to_silence=FIRST/60,seconds_to_return=SECOND/60,
        onset_offsets=list(HITS),results=[verify(a,WIDE,2),verify(b,SMALL,1)])
    if mode==SILK:report['results'].append(verify(alt,SMALL,1,True))
    (EX/'verification.json').write_text(json.dumps(report,indent=2)+'\n','utf-8')
    check()
    print('both studies verified',report['results'][0],flush=True)

if __name__=='__main__':demo(sys.argv[1])
