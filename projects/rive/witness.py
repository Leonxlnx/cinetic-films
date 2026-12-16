"""Post-mux evidence from decoded streams. All long jobs go through the shared queue."""
from film import *
from PIL import Image,ImageDraw,ImageFont
import struct
ARCHIVE=[0,24,57,79,148,153,159,221,229,266,319,333,341,374,407,471,519,561,588,650,697,713,754,790,827,864,889,917,954,969,1003,1016,1054,1105,1137,1154,1189,1205,1228,1243,1284,1312,1334,1350,1364,1408,1454,1484,1539,1559,1588,1648,1675,1718,1738,1761,1822,1875,1911,1919,1946,1959,1969,1981,1998,2003,2035,2088,2108,2149,2170,2223,2261,2293,2316,2325,2339,2368,2410,2484,2504,2514,2524,2557,2603,2699]
CANDIDATES=[0,24,59,80,152,282,308,451,678,761,786,820,841,884,951,958,964,976,985,1094,1171,1248,1434,1587,1675,1761,1849,2196,2216,2239]
ARCHIVE=sorted(set(ARCHIVE+[64,69,355,356,357,1197,1200,1203,1208,1213,
                           1416,1428,2362,2363,2369,2390,2408,2432,2440,2456,
                           2477,2488,2489,2498,2519,2571,2575,2577,2579,2586]))
POSTER=958
CHECK_WIDTH=512
CHECK_HEIGHT=288
def parse_movie(path):
    atoms=[]
    with path.open('rb') as f:
        while f.tell()<path.stat().st_size:
            start=f.tell()
            word=f.read(8)
            if len(word)<8:break
            n,t=struct.unpack('>I4s',word)
            if n==1:n=int.from_bytes(f.read(8),'big')
            elif n==0:n=path.stat().st_size-start
            assert n>=8 and n+start<=path.stat().st_size
            atoms.append([t.decode('latin1'),n])
            if t==b'moov':
                moov=f.read(start+n-f.tell())
            else:f.seek(start+n)
    order=[name for name,_ in atoms]
    assert order.index('moov')<order.index('mdat')
    m=moov.index(b'colrnclx')
    prim,tr,mat,flags=struct.unpack_from('>HHHB',moov,m+8)
    avc=moov.index(b'avcC')
    assert (prim,tr,mat,flags>>7)==(1,1,1,0),(prim,tr,mat,flags>>7)
    return dict(order=atoms,faststart=True,nclx=[prim,tr,mat,flags>>7],avc_profile=moov[avc+5],avc_level=moov[avc+7])
def signal_fields(path):
    cmd=['ffmpeg','-hide_banner','-nostdin','-loglevel','info','-threads','1','-i',path,'-map','0:v:0','-c:v','copy',
         '-bsf:v','trace_headers','-frames:v','1','-f','null','-']
    out=subprocess.run(cmd,capture_output=True,check=True)
    s=out.stderr.decode('utf-8','replace')
    fields=['profile_idc','level_idc','frame_mbs_only_flag','video_signal_type_present_flag',
            'video_full_range_flag','colour_primaries','transfer_characteristics','matrix_coefficients',
            'time_scale','num_units_in_tick','chroma_format_idc','colour_description_present_flag']
    found={}
    for name in fields:
        hit=re.search(r'\b'+name+r'\b[^=\r\n]*=\s*(\d+)',s)
        if hit:found[name]=int(hit.group(1))
    for label in ('colour_primaries','transfer_characteristics','matrix_coefficients','frame_mbs_only_flag','chroma_format_idc'):
        assert found[label]==1,found
    assert found.get('video_full_range_flag',0)==0,found
    return found
def packets(path,total):
    raw=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_packets',
          '-show_entries','packet=pts,dts,duration,flags','-of','json',str(path)])
    packet=json.loads(raw)['packets']
    assert len(packet)==total
    pts=sorted(int(p['pts']) for p in packet)
    dts=[int(p['dts']) for p in packet]
    assert all(v==i*1000 for i,v in enumerate(pts))
    assert all(v==dts[0]+i*1000 for i,v in enumerate(dts))
    assert all(int(p['duration'])==1000 for p in packet)
    keys=sorted(int(p['pts'])//1000 for p in packet if 'K' in p['flags'])
    return dict(packet_count=len(packet),first_pts=pts[0],last_pts=pts[-1],time_base='1/60000',stride=1000,keys=keys)
def properties(path,job):
    record=probe(path)
    v,a=record['streams']
    assert v['time_base']=='1/60000' and int(v['start_pts'])==0 and int(a['start_pts'])==0
    assert v['r_frame_rate']==v['avg_frame_rate']=='60/1'
    assert v['sample_aspect_ratio']=='1:1' and v['pix_fmt']=='yuv420p'
    assert v['field_order']=='progressive' and v['profile']=='High'
    assert v['width']==job.w and v['height']==job.h
    assert (v['color_space'],v['color_primaries'],v['color_transfer'],v['color_range'])==('bt709','bt709','bt709','tv')
    assert int(v['duration_ts'])==job.count*1000
    assert a['codec_name']=='aac' and a['channels']==2 and a['channel_layout']=='stereo'
    assert int(a['sample_rate'])==48000 and abs(int(a['duration_ts'])-800*job.count)<=48
    assert abs(float(record['format']['duration'])-job.seconds)<.001
    def clean(stream):
        keys='codec_name profile width height pix_fmt sample_aspect_ratio field_order color_range color_space color_transfer color_primaries level nb_frames avg_frame_rate time_base start_pts duration_ts duration bit_rate sample_rate channels channel_layout'.split()
        return {k:stream[k] for k in keys if k in stream}
    result=dict(name=path.name,bytes=path.stat().st_size,sha256=sha(path),duration=float(record['format']['duration']),
                video=clean(v),audio=clean(a),container=parse_movie(path),sps=signal_fields(path),cadence=packets(path,job.count))
    tags=record['format'].get('tags',{})
    assert all('astra6' not in str(x).lower() and 'users' not in str(x).lower() for x in tags.values())
    result['title']=tags.get('title')
    return result
def board(items,path,cols=4,w=330):
    h=round(w*9/16)
    sheet=Image.new('RGB',(cols*(w+3)+3,math.ceil(len(items)/cols)*(h+21)+4),'#26252a')
    pen=ImageDraw.Draw(sheet);font=ImageFont.truetype(str(A/'Inter.ttf'),12)
    for j,(f,im) in enumerate(items):
        x=j%cols*(w+3)+3;y=j//cols*(h+21)+3
        sheet.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
        pen.text((x+3,y+h+1),f'{f:04d}      {f/60:5.2f}s','#cbcaf2',font=font)
    sheet.save(path,quality=95,subsampling=0)
def ranges(x,flag,minlen):
    result=[];first=None
    for i,b in enumerate([flag(v) for v in x]+[False]):
        if first is None and b:first=i
        if first is not None and not b:
            if i-first>=minlen:result.append([first,i])
            first=None
    return result
def decoded_frames(path,width,height,sections=None):
    cfg=(f'scale={width}:{height}:flags=bicubic+accurate_rnd+full_chroma_int:'
        'in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24')
    if sections:
        mask='+'.join(f'between(n,{a},{b-1})' for a,b in sections)
        cfg="select='"+mask+"',"+cfg
    cmd=['ffmpeg','-hide_banner','-nostdin','-xerror','-loglevel','error','-err_detect','explode',
         '-threads','1','-filter_threads','1','-i',str(path),'-map','0:v:0','-an','-vf',cfg,
         '-fps_mode','passthrough','-threads','1','-c:v','rawvideo','-f','rawvideo','pipe:1']
    if sections:cmd[-1:-1]=['-frames:v',str(sum(b-a for a,b in sections))]
    n=3*width*height
    child=subprocess.Popen(cmd,stdout=subprocess.PIPE,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
    try:
        while True:
            data=child.stdout.read(n)
            if not data:break
            if len(data)!=n:raise RuntimeError('incomplete RGB frame')
            yield np.frombuffer(data,np.uint8).reshape(height,width,3)
        child.stdout.close()
        if child.wait():raise RuntimeError('strict video decode failed')
    finally:
        if child.poll() is None:child.terminate();child.wait()
def audit(path,j):
    from build import KEYS
    cv2=cv();label=j.name
    lines=[x['sample'] for x in read(D/'edit.json') if 'line' in x]
    details=read(D/'details.json')
    checks=[v[0] for v in details]
    gallery=[i for i in CANDIDATES if j.start<=i<j.stop]
    picks=[i for i in ARCHIVE if j.start<=i<j.stop]
    cuts=[i for i in KEYS if j.start<=i<j.stop]
    report_frames=sorted(set([j.start,j.stop-1]+picks+gallery+checks+lines+cuts))
    held={};diff=[];old=None
    for i,array in enumerate(decoded_frames(path,CHECK_WIDTH,CHECK_HEIGHT)):
        f=i+j.start
        if not i%270:guard.budget(D,10)
        if f in report_frames:held[f]=Image.fromarray(array).copy()
        if old is not None:
            delta=cv2.absdiff(array,old)
            avg=cv2.mean(delta)
            gray=cv2.cvtColor(delta,cv2.COLOR_RGB2GRAY)
            diff.append([f,round(sum(avg[:3])/3,4),int(gray.max()),round(float(cv2.countNonZero(cv2.threshold(gray,5,255,cv2.THRESH_BINARY)[1]))/gray.size,5)])
        old=array
    assert i+1==j.count,(i+1,j.count)
    save(N/f'{label}-motion.json',diff)
    board([(n,held[n]) for n in lines if n in held],P/(label+'-words.jpg'),4,374)
    for ix,k in enumerate(range(0,len(picks),24)):
        board([(n,held[n]) for n in picks[k:k+24]],P/f'{label}-view-{ix}.jpg',4,341)
    board([(n,held[n]) for n in gallery],P/f'{label}-gallery.jpg',4,322)
    values=[v[1] for v in diff]
    quiet=ranges(values,lambda d:d<.012,7)
    runs=[[j.start+a,j.start+b] for a,b in quiet]
    peaks=sorted(diff,key=lambda line:-line[1])[:16]
    stop=[v[1] for v in diff if 1926<=v[0]<=1951]
    end=[v[1] for v in diff if v[0]>=2604]
    check=seek(path,j,held)
    return dict(strict_decoded=i+1,small_motion_runs=runs,largest_changes=peaks,
                pause_max_mad=max(stop,default=0),tail_max_mad=max(end,default=0),seeking=check)
def seek_image(path,frame,small=False):
    cfg=('scale='+('512:288' if small else 'iw:ih')+':flags=bicubic+accurate_rnd+full_chroma_int:'
         'in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24')
    raw=ff(['-ss',max(0.,(frame-.19)/60),'-i',path,'-an','-frames:v',1,'-vf',cfg,'-fps_mode','passthrough',
                '-threads','1','-c:v','rawvideo','-f','rawvideo','pipe:1'],stdout=subprocess.PIPE).stdout
    w,h=(CHECK_WIDTH,CHECK_HEIGHT) if small else ((lambda d:(d['width'],d['height']))(probe(path)['streams'][0]))
    assert len(raw)==w*h*3,(frame,len(raw))
    return Image.frombytes('RGB',(w,h),raw)
def seek(path,j,held):
    candidates=[j.stop-1,POSTER,827,1154,356,1334,2362,2440,2489,2491,2519,2575,1761,1919,j.start]
    result=[]
    for f in candidates:
        if f not in held:continue
        seeked=seek_image(path,f-j.start,True)
        d=np.abs(np.asarray(seeked,dtype='i2')-np.asarray(held[f],dtype='i2'))
        result.append(dict(frame=f,mean=round(float(d.mean()),6),maximum=int(d.max())))
    return result
def scope(path,label):
    cmd=['ffmpeg','-nostdin','-hide_banner','-xerror','-err_detect','explode','-threads','1','-filter_threads','1','-i',path,'-vn',
         '-af','ebur128=peak=true:framelog=verbose','-f','null','-']
    p=subprocess.run(cmd,capture_output=True,check=True)
    out=p.stderr.decode('utf-8','replace').split('Summary:')[-1]
    (N/f'{label}-ebu.txt').write_text(out,encoding='utf-8')
    return dict(lufs=float(re.search(r'\bI:\s*(-?\d+\.\d+)',out)[1]),true=float(re.search(r'\bPeak:\s*(-?\d+\.\d+)',out)[1]))
def audio(path,j):
    from mix import check,designed,listen,FS,excerpt
    n=j.count*800
    raw=ff(['-xerror','-err_detect','explode','-i',path,'-map','0:a:0','-ar',48000,'-ac',2,'-vn','-f','f32le','pipe:1'],stdout=subprocess.PIPE).stdout
    y=np.frombuffer(raw,'<f').reshape(-1,2)
    assert n<=len(y)<=n+1024,(len(y),n)
    ebu=scope(path,path.stem)
    report=dict(decoded_frames=len(y),presentation_frames=n,ebu=ebu)
    if j.name=='trial':
        excerpt(y[:n],path.stem+'.wav',d=n/FS)
    else:
        metrics=check(y[:n],designed(),path.stem,final=j.name=='final')
        from recognize import coupling
        report['input_agreement']=coupling(y[:n],path.stem,report)
        listen(y[:n],path.stem)
        report.update(metrics)
    return report
def poster(path,f=POSTER):
    from io import BytesIO
    im=seek_image(path,f)
    assert im.size==(1920,1080)
    target=D/'poster.jpg'
    photo=BytesIO()
    im.save(photo,format='JPEG',quality=97,subsampling=0,optimize=True)
    if not target.is_file() or target.read_bytes()!=photo.getvalue():
        target.write_bytes(photo.getvalue())
    return dict(frame=f,sha256=sha(target),bytes=target.stat().st_size)
def review(j):
    paths=[P/'score-a.mp4',P/'score-b.mp4'] if j.name=='trial' else [D/(j.name+'.mp4')]
    for i,file in enumerate(paths):
        print('inspect',file.name,flush=True)
        guard.budget(D,10)
        facts=properties(file,j)
        if not i:
            facts['picture']=audit(file,j)
            from truth import picture
            facts['inspection']=picture(file,j)
            from stones import proof
            facts['contact_sheet']=proof(j,file)
            if j.name!='trial':
                from recognize import check
                facts['contour']=check(file,j.name)
        facts['track']=audio(file,j)
        if j.name=='final':
            facts['poster']=poster(file)
        save(N/(file.stem+'-receipt.json'),facts)
        print(file.name,'bytes',facts['bytes'],'duration',facts['duration'],'EBU',facts['track']['ebu'],flush=True)
        if not i:print('seek',facts['picture']['seeking'],flush=True)
        if j.name!='trial':
            assert facts['track']['decoded']['true']<=-1.20
            assert -15<=facts['track']['decoded']['lufs']<=-14
    from audible import annotate
    annotate(j)
if __name__=='__main__':
    from build import get_job,KEYS
    review(get_job(sys.argv[1]))
