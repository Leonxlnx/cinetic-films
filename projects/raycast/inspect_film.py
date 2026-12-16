"""Delivery checks, using one strict picture decode per complete pass.

Check timing from packets, stream headers and codec VUI. Decode via an
explicit Rec.709 inverse transform. Build the poster, crop details, change
trace and contact sheets during that same pass. No raw image sequence.
"""
from project import *
from build import PROFILES,READ_FILTER,hash_file,timing,save_log
import json,re,struct,hashlib,time,csv,argparse
import numpy as np
import cv2
from PIL import Image
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)

LOCK=2584
CLOSE_LOOK=(30,54,119,204,232,299,325,368,420,448,503,547,613,651,
            705,733,819,850,932,939,951,1067,1110,1140,1166,1194,1222,1236,1271,1300,
            1346,1369,1376,1380,1437,1493,1554,1572,1624,1645,1665,1728,
            1807,1900,1978,2004,2026,2040,2048,2055,2067,2100,2155,2160,
            2186,2218,2266,2280,2298,2340,2400,2440,2469,2491,2528,2550,2584)
PRETTY=(4,24,43,161,386,452,634,756,890,1003,1084,1198,1319,1374,
        1436,1494,1645,1849,1945,1972,2094,2148,2218,2222,2338,2374,2535,2640)

def mp4_headers(path):
    atoms=[]
    moov=b''
    with path.open('rb') as src:
        end=path.stat().st_size
        while src.tell()<end:
            offset=src.tell()
            n,k=struct.unpack('>I4s',src.read(8))
            if n==1:n=struct.unpack('>Q',src.read(8))[0]
            elif n==0:n=end-offset
            if n<8 or offset+n>end:raise ValueError((offset,k,n))
            atoms.append(k.decode('ascii'))
            if k==b'moov':moov=src.read(offset+n-src.tell())
            src.seek(offset+n)
    assert atoms.index('moov')<atoms.index('mdat')
    targets=[]
    for found in re.finditer(b'colrnclx',moov):
        prim,trc,matrix,flag=struct.unpack_from('>HHHB',moov,found.end())
        targets.append([prim,trc,matrix,flag>>7])
    assert [1,1,1,0] in targets,targets
    # Look at the actual H.264 sequence parameter set as well as nclx.
    raw=qrun(['ffmpeg','-hide_banner','-v','verbose','-nostdin','-threads','1',
        '-i',path,'-map','0:v:0','-c:v','copy','-frames:v','1','-bsf:v','trace_headers',
        '-f','null','-'],stderr=sp.PIPE).stderr.decode('utf-8','replace')
    desired=dict(profile_idc=100,frame_mbs_only_flag=1,video_full_range_flag=0,
                 colour_primaries=1,transfer_characteristics=1,matrix_coefficients=1)
    actual={}
    for token,value in desired.items():
        pattern=r'\b'+token+r'\b[^=\r\n]*=\s*(\d+)'
        rows=[int(v)for v in re.findall(pattern,raw)]
        actual[token]=sorted(set(rows))
        if set(rows)!={value}:raise ValueError((token,value,rows))
    return dict(order=atoms,nclx=targets,sequence=actual)

def packet_clock(plan):
    data=qrun(['ffprobe','-v','error','-select_streams','v:0','-show_packets',
          '-show_entries','packet=pts,dts,duration,flags','-of','json',plan.path],stdout=sp.PIPE)
    packets=json.loads(data.stdout)['packets']
    assert len(packets)==plan.count
    pts=sorted(int(v['pts'])for v in packets)
    dts=[int(v['dts'])for v in packets]
    assert pts==list(range(0,plan.count*1000,1000))
    assert all(v-u==1000 for u,v in zip(dts,dts[1:]))
    assert all(int(v['duration'])==1000 for v in packets)
    keys=sorted(plan.first+int(v['pts'])//1000 for v in packets if 'K' in v['flags'])
    return dict(packets=len(packets),first=pts[0],last=pts[-1],delta=1000,keyframes=keys)

def audio_clock(path,frames):
    args=['ffprobe','-v','error','-select_streams','a:0','-show_packets','-show_entries',
          'packet=pts,dts,duration,flags,side_data_list:packet_side_data=side_data_type,skip_samples,discard_padding',
          '-of','json',path]
    data=json.loads(qrun(args,stdout=sp.PIPE).stdout)['packets']
    first=data[0]
    last=data[-1]
    skip=sum(int(item.get('skip_samples',0))for item in first.get('side_data_list',[]))
    begin=int(first['pts'])+skip
    end=int(last['pts'])+int(last['duration'])
    assert begin==0 and end==frames*800,(begin,end,frames)
    assert all(int(item['dts'])==int(item['pts'])for item in data)
    assert all(int(a['pts'])+int(a['duration'])==int(b['pts'])for a,b in zip(data,data[1:]))
    return dict(packets=len(data),encoder_priming=skip,start_sample=begin,end_sample=end,
                last_packet_samples=int(last['duration']),playable_seconds=(end-begin)/48000)

class Sheet:
    def __init__(self,path,frames,cols,w,crop=None):
        self.path=path
        self.frames=list(frames)
        self.cols=cols
        self.crop=crop
        self.w=w if crop is None else crop[2]
        self.h=round(w*9/16)if crop is None else crop[3]
        rows=(len(self.frames)+cols-1)//cols
        self.sheet=np.full((rows*(self.h+19),cols*(self.w+2),3),28,dtype=np.uint8)
        self.seen=0
    def add(self,i,frame):
        row,col=divmod(i,self.cols)
        x=col*(self.w+2)+1
        y=row*(self.h+19)
        if self.crop:
            a,b,w,h=self.crop
            tile=frame[b:b+h,a:a+w]
        else:
            tile=cv2.resize(frame,(self.w,self.h),interpolation=cv2.INTER_AREA)
        self.sheet[y:y+self.h,x:x+self.w]=tile
        cv2.putText(self.sheet,str(self.frames[i]),(x+6,y+self.h+13),
                    cv2.FONT_HERSHEY_SIMPLEX,.43,(224,228,240),1,lineType=cv2.LINE_AA)
        self.seen+=1
        if self.seen==len(self.frames):
            assert cv2.imwrite(str(self.path),self.sheet,[cv2.IMWRITE_JPEG_QUALITY,96])
            self.sheet=None

def sheets(plan,out):
    index={}
    def one(name,frames,cols=6,w=240,crop=None):
        s=Sheet(out/(name+'.jpg'),frames,cols,w,crop)
        for i,k in enumerate(s.frames):index.setdefault(k,[]).append((s,i))
    if plan.count<1000:
        frames=list(range(plan.first,plan.stop,5))
        n0=48
    else:
        frames=list(range(plan.first,plan.stop,15))
        n0=60
    for j in range(0,len(frames),n0):
        one(f'overview-{j//n0+1}',frames[j:j+n0])
    if plan.first<=1180 and plan.stop>=1345:
        # A crop of the actual phrase as it becomes a hurdle. A reading
        # check needs every part of the word movement, not just its rest.
        scale=plan.width/W
        box=tuple(round(k*scale)for k in (530,465,865,278))
        for i,start in enumerate((1180,1240,1300)):
            one(f'line-{i+1}',range(start,min(start+60,1345),5),2,0,box)
    if plan.first<=1542 and plan.stop>=1558:
        # Follow the full transfer from the event line into the paint.
        box=tuple(round(k*plan.width/W)for k in (620,650,386,368))
        one('return',range(1542,1558),4,0,box)
    if plan.first<=1792 and plan.stop>=2005:
        one('zip',range(1792,1872,4),5,305)
        one('export',list(range(1922,1960,6))+list(range(1960,1988,2))
            +[1992,1998,2000,2004],5,300)
        box=tuple(round(k*plan.width/W)for k in (666,890,588,139))
        one('confirmation',range(1970,2012,3),2,0,box)
    beats=json.loads((D/'edit.json').read_bytes())
    samples=[b['sample']for b in beats if plan.first<=b.get('sample',-1)<plan.stop]
    for i in range(0,len(samples),12):
        one(f'edit-{1+i//12}',samples[i:i+12],3,414)
    events=[q for q in CLOSE_LOOK if plan.first+3<=q<plan.stop-3]
    for j in range(0,len(events),8):
        tile=[s+d for s in events[j:j+8]for d in (-3,-2,-1,0,1,2,3)]
        one(f'joins-{events[j]:04}',tile,7,213)
    close=json.loads((D/'details.json').read_bytes())
    for f,x,y in close:
        if f-4<plan.first or f+4>=plan.stop:continue
        s=plan.width/W
        a=min(plan.width-344,max(0,round(s*x)-172))
        b=min(plan.height-228,max(0,round(s*y)-114))
        one(f'detail-{f:04}',range(f-4,f+5),3,344,(a,b,344,228))
    return index

def read_exact(pipe,target):
    view=memoryview(target).cast('B')
    n=0
    while n<len(view):
        m=pipe.readinto(view[n:])
        if not m:break
        n+=m
    if n and n!=len(view):raise RuntimeError('Partial video frame')
    return n

def inspect_end(array):
    h,w,_=array.shape
    bg=np.array(tuple(int(t)for t in array[20,20]))
    diff=cv2.absdiff(array,tuple(int(t)for t in bg))
    channels=cv2.split(diff)
    biggest=cv2.max(channels[0],cv2.max(channels[1],channels[2]))
    values=[]
    for q in (35,80,115):
        rect=cv2.boundingRect(cv2.compare(biggest,q,cv2.CMP_GT))
        x,y,a,b=rect
        values.append(dict(level=q,box=list(rect),error=[round(x+.5*(a-w),2),round(y+.5*(b-h),2)]))
    return dict(paper=bg.tolist()[::-1],bounds=values)

def still(path,bgr):
    Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB)).save(path,quality=98,subsampling=0,optimize=True)
def mark_delta(a,b):
    small=cv2.absdiff(a,b)
    means=cv2.mean(small)
    change=means[0]if small.ndim==2 else sum(means[:3])/3
    return float(change),int(small.max())

def decode_movie(plan,out,poster=None):
    from read_line import Phrase
    cmd=['ffmpeg','-nostdin','-v','error','-xerror','-err_detect','explode',
         '-threads','2','-filter_threads','1','-i',str(plan.path),'-map','0:v:0',
         '-vf',READ_FILTER,'-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','-']
    tasks=sheets(plan,out)
    pixels=np.empty((plan.height,plan.width,3),dtype='uint8')
    path=out/'decode.txt'
    stats=[]
    last=None
    before=None
    impulse=[]
    caption=Phrase(plan.width)if plan.first<=1183 and plan.stop>=1330 else None
    frames=0
    pairs=[]
    holds=[]
    pair_starts=[]
    lock=None
    reports={}
    title_last=None
    begin=time.perf_counter()
    with path.open('wb') as errors:
        proc=sp.Popen(cmd,stdout=sp.PIPE,stdin=sp.DEVNULL,stderr=errors,bufsize=0,
                      creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
        try:
            while read_exact(proc.stdout,pixels):
                i=frames+plan.first
                if frames%240==0:check()
                if frames%600==0:print(utc(),plan.name,'decode',i,flush=True)
                for table,slot in tasks.get(i,[]):table.add(slot,pixels)
                if caption:caption.compare(i,pixels)
                if i==poster and plan.name=='final':
                    still(D/'poster.jpg',pixels)
                    reports['poster']=dict(frame=i,sha256=hash_file(D/'poster.jpg'))
                if i in PRETTY:
                    if plan.count<1000 or plan.name=='preview' or i in (43,387,1319,1645,1972,2218,2338,2640):
                        still(out/f'frame-{i:04}.jpg',pixels)
                thumb=cv2.resize(pixels,(320,180),interpolation=cv2.INTER_AREA)
                y=cv2.cvtColor(thumb,cv2.COLOR_BGR2GRAY)
                diff,peak=mark_delta(y,last)if last is not None else (0.,0)
                if before is not None:
                    # The part of the picture change that reverses on
                    # the very next frame. Rank it independently of speed.
                    gap=cv2.mean(cv2.absdiff(y,before))[0]
                    excess=max(0.,(stats[-1][2]+diff-gap)*.5)
                    impulse.append([i-1,round(excess,5)])
                stats.append([i,round(cv2.mean(y)[0],6),round(diff,6),peak])
                if frames>0 and peak==0:
                    if holds and holds[-1][1]==i-1:holds[-1][1]=i
                    else:holds.append([i-1,i])
                if i>=LOCK:
                    if lock is None:
                        lock=pixels.copy()
                        reports['end']=inspect_end(lock)
                    if i==plan.stop-1:
                        reports['last']=inspect_end(pixels)
                    d,m=mark_delta(lock,pixels)
                    pairs.append([round(d,6),m])
                before,last=last,y
                frames+=1
            if proc.wait()!=0:
                errors.flush()
                raise RuntimeError(path.read_text('utf-8',errors='replace')[-1250:])
        except BaseException:
            if proc.poll() is None:proc.kill()
            proc.wait()
            raise
    assert path.stat().st_size==0
    assert frames==plan.count,frames
    assert all(q.sheet is None for v in tasks.values()for q,_ in v)
    if pairs:
        reports['held']=dict(frames=len(pairs),max_mean_change=max(v[0]for v in pairs),
                           max_pixel_change=max(v[1]for v in pairs))
    with (out/'luma.csv').open('w',encoding='utf-8',newline='')as f:
        writer=csv.writer(f)
        writer.writerow(['frame','mean_luma','mean_abs_difference','max_abs_difference'])
        writer.writerows(stats)
    if caption:
        reports['title']=caption.result()
        print('Read check',reports['title'],flush=True)
    reports.update(decoded=frames,elapsed=round(time.perf_counter()-begin,3),
        repeated_thumbnail=holds,
        largest_reversals=sorted(impulse,key=lambda k:-k[1])[:20],
        largest_changes=sorted(stats,key=lambda k:-k[2])[:20])
    return reports

def check_movie(plan,poster=None):
    check()
    out=D/'proof'/plan.name
    out.mkdir(exist_ok=True)
    metadata=timing(plan,plan.path)
    audio=metadata['streams'][1]
    result=dict(name=plan.name,bytes=plan.path.stat().st_size,sha256=hash_file(plan.path),
                packets=packet_clock(plan),audio_packets=audio_clock(plan.path,plan.count),
                headers=mp4_headers(plan.path))
    if plan.name=='final' and poster is None:poster=2218
    picture=decode_movie(plan,out,poster)
    result['picture']=picture
    import mix
    raw=mix.decode(plan.path)
    valid=result['audio_packets']['end_sample']
    extra=len(raw)-valid
    assert 0<=extra<1024,extra
    result['audio_packets']['decoder_tail_samples']=extra
    result.update(audio=mix.measure(plan.path),mono=mix.mono_score(raw[:valid]),
                  audio_kbps=int(audio['bit_rate'])/1000)
    del raw
    if plan.name in ('preview','final'):
        import sync
        p=D/'matches.json'if plan.name=='final'else out/'matches.json'
        found=sync.verify(plan.path,p,report=out/'foley-search.json')
        result['evidence']={k:sum(v['evidence']==k for v in found)for k in ('match','weak','ambiguous')}
    result['finish']=utc()
    save_log(out/'verification.json',result)
    print(utc(),plan.name,'validated',result['bytes'],result['sha256'],flush=True)
    print(result['audio'],'longest holds',sorted(picture['repeated_thumbnail'],key=lambda r:r[0]-r[1])[:5],flush=True)
    if plan.name=='final':
        assert picture['held']['frames']==COUNT-LOCK
        assert 'poster' in picture
        assert -15<=result['audio']['lufs']<=-14 and result['audio']['dBTP']<=-1.2
        for key in ('end','last'):
            print(key,picture[key],flush=True)
            assert all(max(map(abs,row['error']))<=1.5 for row in picture[key]['bounds'])
    return result

if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('stage',choices=list(PROFILES))
    args.add_argument('--poster',type=int)
    a=args.parse_args()
    check_movie(PROFILES[a.stage],a.poster)
