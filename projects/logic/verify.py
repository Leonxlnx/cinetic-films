"""Strict independent decode, timing, codec, color and audio checks. Queue work only."""
from draw import D,A,OUT,CACHE,guard
import os,sys,subprocess,re,json,csv
from fractions import Fraction
from itertools import groupby
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import numpy as np
from clockwork import FPS,SIGN
from sources import sf,SR,SPF
from level import levels,db,signal,loudness
FF=['ffmpeg','-hide_banner','-nostdin','-y','-filter_threads','1','-filter_complex_threads','1']
SHOW=['ffprobe','-v','error','-of','json','-threads','2']
def run(cmd):
    return subprocess.check_output(cmd,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
def write(path,info):
    path.write_text(json.dumps(info,indent=2,ensure_ascii=False)+'\n','utf-8')
def inspect_file(p,movie):
    meta=json.loads(run(SHOW+['-show_streams','-show_format',str(movie)]))
    streams=meta['streams']
    assert len(streams)==2
    v,a=streams
    def check(info,match):
        for k,want in match.items():
            got=info.get(k)
            if got!=want:raise ValueError(f'{k} was {got!r}, expected {want!r}.')
    count=p.hi-p.lo
    check(v,dict(codec_name='h264',profile='High',level=42,width=p.width,height=p.height,
        pix_fmt='yuv420p',r_frame_rate='60/1',avg_frame_rate='60/1',field_order='progressive',
        color_range='tv',color_space='bt709',color_primaries='bt709',color_transfer='bt709',
        sample_aspect_ratio='1:1',display_aspect_ratio='16:9',time_base='1/60000',start_pts=0,
        duration_ts=count*1000,nb_frames=str(count)))
    check(a,dict(codec_name='aac',profile='LC',channels=2,channel_layout='stereo',
        sample_rate=str(SR),time_base='1/48000',start_pts=0,duration_ts=count*SPF))
    assert abs(float(meta['format']['duration'])-p.duration)<1.e-6
    assert float(meta['format']['start_time'])==0.
    tags=meta['format']['tags']
    txt=(D/'public.txt').read_text('utf-8-sig').strip()
    if tags.get('title')!='Piplet / Bell Street' or tags.get('comment','').strip()!=txt:
        raise ValueError(f'Check title and music credit. Got {tags}')
    packets=json.loads(run(SHOW+['-show_packets',str(movie)]))['packets']
    video,audio=([x for x in packets if x['stream_index']==k]for k in (0,1))
    for group in (video,audio):
        assert all(i['dts']<j['dts']for i,j in zip(group,group[1:])), 'Nonmonotonic DTS'
    pts=sorted(q['pts']for q in video)
    assert pts==list(range(0,count*1000,1000)), 'Irregular video PTS'
    assert all(q.get('duration')==1000 for q in video),'Irregular picture duration'
    first=audio[0]
    priming=sum(x.get('skip_samples',0)for x in first.get('side_data_list',[]))
    assert first['pts']+priming==0
    assert audio[-1]['pts']+audio[-1]['duration']==count*SPF
    assert all(x['pts']+x['duration']==y['pts']for x,y in zip(audio,audio[1:]))
    with movie.open('rb') as fp:
        head=fp.read(1<<20)
        moov=head.find(b'moov');mdat=head.find(b'mdat')
        assert 0<moov<mdat, 'Faststart index missing'
        assert head.find(b'colrnclx\x00\x01\x00\x01\x00\x01\x00')>0,'Missing Rec.709 nclx'
    trace=run(FF+['-loglevel','info','-threads','1','-i',str(movie),'-map','0:v:0','-frames:v','1',
            '-an','-c:v','copy','-bsf:v','trace_headers','-f','null','-']).decode('utf-8',errors='replace')
    vui={}
    for k in ('frame_mbs_only_flag','colour_primaries','transfer_characteristics','matrix_coefficients',
            'video_full_range_flag','time_scale','num_units_in_tick','fixed_frame_rate_flag'):
        match=re.search(r'\b'+k+r'\s+[01]+\s+=\s+(\d+)',trace)
        if match:vui[k]=int(match.group(1))
    if not vui:(CACHE/(p.name+'-headers.log')).write_text(trace,'utf-8')
    check(vui,dict(frame_mbs_only_flag=1,colour_primaries=1,transfer_characteristics=1,matrix_coefficients=1))
    assert not vui.get('video_full_range_flag',0)
    assert Fraction(vui['time_scale'],2*vui['num_units_in_tick'])==60
    write(CACHE/(p.name+'-probe.json'),meta)
    return dict(width=v['width'],height=v['height'],frames=len(video),duration=p.duration,
        fps=60,codec=v['codec_name'],profile=v['profile'],field_order=v['field_order'],
        pix_fmt=v['pix_fmt'],sar=v['sample_aspect_ratio'],color_range=v['color_range'],
        color_space=v['color_space'],moov_before_mdat=True,nclx='1-1-1 limited',h264_vui=vui,
        audio=a['codec_name'],sample_rate=int(a['sample_rate']),channels=a['channels'],skip_samples=priming,
        presentation_starts=[float(v['start_time']),float(a['start_time'])],
        audio_kbps=int(a['bit_rate'])/1000.,video_kbps=int(v['bit_rate'])/1000.,
        video_pts_step=1000,video_timescale=60000,check_dts='strictly increasing',audio_packets=len(audio),
        keyframes=sorted(p.lo+x['pts']//1000 for x in video if 'K'in x['flags']))
# The film's critical joins and two distinct reads for each main control.
READS=[
 ('source',[0,17,28,43,48,53,55,59,64,76,88,97,103,109,120,136,140,144,148,152,155,162,171,180,185,193,201,206,214,217]),
 ('keys',[217,232,248,255,269,282,293,302,307,314,322,330,331,343,374,388,397,426,438,448,454,465,476,483,503,540,577,589,596,615]),
 ('drum',[615,618,621,624,628,633,634,637,645,668,671,672,678,690,691,703,717,728,729,744,754,775,786,815,843,861,879,899,919,937]),
 ('score',[937,949,956,963,969,977,982,991,999,1006,1011,1018,1025,1032,1042,1054,1089,1108,1127,1146,1165,1184,1205,1207,1214,1223,1228,1233,1239,1241]),
 ('hold',[1241,1248,1267,1280,1287,1294,1305,1315,1325,1340,1354,1368,1397,1428,1440,1450,1460,1471,1480,1488,1499,1511,1522,1532,1543,1544,1550,1559,1565,1571]),
 ('day',[1544,1559,1571,1584,1598,1612,1626,1649,1657,1662,1668,1669,1676,1678,1687,1693,1694,1695,1698,1704,1711,1729,1748,1752,1768,1785,1801,1812,1829,1846]),
 ('switch',[1846,1847,1855,1863,1874,1883,1891,1904,1916,1927,1935,1941,1942,1949,1956,1965,1972,1976,1981,1985,1988,1990,1993,1995,1997,1998,1999,2004,2016,2023]),
 ('night',[1999,2008,2018,2027,2033,2046,2056,2064,2075,2088,2094,2105,2117,2125,2131,2142,2149,2150,2157,2168,2179,2195,2208,2222,2233,2240,2249,2258,2271,2284]),
 ('cover',[2284,2292,2301,2302,2311,2324,2342,2360,2379,2390,2401,2418,2430,2439,2440,2444,2449,2453,2456,2457,2461,2466,2470,2473,2477,2479,2481,2485,2487,2497]),
 ('return',[2497,2506,2511,2512,2516,2526,2527,2531,2532,2535,2537,2541,2545,2548,2553,2559,2564,2567,2570,2574,2578,2583,2587,2591,2594,2597,2598,2601,2651,2699])]
PLATES=[0,28,55,120,180,301,345,558,634,801,1089,1267,1397,1626,1695,1711,1729,1752,1891,
        1942,1956,1965,1999,2033,2055,2081,2119,2150,2181,2195,2302,2342,2453,2487,2512,2598,2699]
POSTER=1956
VW,VH=320,180
def strip(folder,name,frames,bank,data):
    if not frames:return
    font=ImageFont.truetype(str(CACHE/'F490.ttf'),14)
    cols=5
    grid=Image.new('RGB',(cols*VW,((len(frames)+cols-1)//cols)*(VH+21)),(27,28,36))
    draw=ImageDraw.Draw(grid)
    for i,f in enumerate(frames):
        x=i%cols*VW;y=i//cols*(VH+21)
        grid.paste(bank[f],(x,y))
        val=data[f]
        caption=f'{f:04d}      {f/60:5.2f}s      {val[2]:5.1f}% changed'
        draw.text((x+4,y+VH+1),caption,fill='#dcdce1',font=font)
    grid.save(folder/(name+'.jpg'),quality=94,subsampling=0)
def box(photo):
    pix=np.asarray(photo.convert('RGB')).astype('int16')
    diff=np.max(abs(pix-pix[0,0]),axis=2)
    ys,xs=np.where(diff>52)
    edges=list(map(int,(xs.min(),ys.min(),xs.max()+1,ys.max()+1)))
    center=[(edges[i]+edges[i+2])/2 for i in [0,1]]
    return dict(box=edges,center=center)
def detail_proof(plate,folder,items):
    # Every thumbnail here is an unscaled crop from a decoded master frame.
    # The sixteenth cell checks the optical center of the actual last picture.
    assert 10<=len(items)<=15
    items=[*items,[2699,960,540]]
    w,h=536,270
    color=(23,24,36)
    canvas=Image.new('RGB',(4*w,4*(h+27)),color)
    draw=ImageDraw.Draw(canvas)
    face=ImageFont.truetype(str(CACHE/'F490.ttf'),17)
    for i,(f,x,y) in enumerate(items):
        l=min(max(x-w//2,0),1920-w);u=min(max(y-h//2,0),1080-h)
        with Image.open(plate(f))as still:
            patch=still.crop((l,u,l+w,u+h))
        x0=w*(i%4);y0=(h+27)*(i//4)
        canvas.paste(patch,(x0,y0))
        draw.text((x0+7,y0+h+2),f'{f:04d}      {x}, {y}',font=face,fill=(227,228,240))
    canvas.save(folder/'details.png',compress_level=2)
def decode(p,movie):
    guard.budget(D,10)
    folder=OUT/(p.name+'-check')
    folder.mkdir(exist_ok=True)
    raw=CACHE/(p.name+'-audio.f32')
    plates=[f for f in PLATES if p.lo<=f<p.hi]
    if p.name=='challenge':plates.extend([1847,1942,1988,2023]);plates=sorted(set(plates))
    if p.name=='final':
        items=json.loads((D/'details.json').read_text('utf-8'))
        assert 10<=len(items)<=15
        plates=sorted({*plates,52,1988,2232,POSTER,*[f for f,x,y in items]})
    reads=[(tag,[f for f in frames if p.lo<=f<p.hi])for tag,frames in READS]
    collect={f for k,frames in reads for f in frames}
    # Inspect joins, pedal cadence, gaze and wheel registration at source cadence.
    for n in (54,138,206,457,623,713,996,1225,1475,1689,1891,1989,2033,2117,2150,2302,2453,2478,2540):
        batch=[f for f in range(n-7,n+8)if p.lo<=f<p.hi]
        if batch:
            reads.append((f'join-{n}',batch))
            collect.update(batch)
    small=f'scale={VW}:{VH}:flags=area:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'
    select='+'.join(f'eq(n,{f-p.lo})'for f in plates)
    full='scale=iw:ih:flags=lanczos+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'
    still=f"select='{select}',"+full
    cmd=FF+['-v','error','-xerror','-err_detect','explode','-threads','2','-i',str(movie),
        '-map','0:v:0','-vf',small,'-c:v','rawvideo','-threads:v','1','-fps_mode','passthrough',
        '-f','rawvideo','pipe:1','-map','0:a:0','-c:a','pcm_f32le','-threads:a','1','-f','f32le',str(raw),
        '-map','0:v:0','-vf',still,'-c:v','png','-compression_level','2','-threads:v','1','-fps_mode','passthrough',
        '-start_number','0',str(folder/'decoded-%03d.png')]
    data={};bank={};prev=None;f=p.lo
    log=CACHE/(p.name+'-decode.log')
    with log.open('wb')as err:
        proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=err,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            while True:
                block=proc.stdout.read(VW*VH*3)
                if not block:break
                if f%240==0:guard.budget(D,10)
                frame=np.frombuffer(block,dtype='uint8').reshape((VH,VW,3))
                if f in collect:bank[f]=Image.fromarray(frame.copy())
                if prev is None:delta=np.zeros_like(frame)
                else:delta=np.maximum(prev,frame)-np.minimum(prev,frame)
                change=(delta.max(axis=2)>16)
                data[f]=[f,round(float(delta.mean()),5),round(float(change.mean())*100,5),
                    round(float(frame.mean()),3),int(delta.max())]
                prev=frame;f+=1
        finally:
            proc.stdout.close()
            result=proc.wait()
    if result:raise RuntimeError('Decode error '+log.read_text('utf-8',errors='replace')[-2500:])
    if f!=p.hi:raise ValueError(f'{f-p.lo} decoded frames, expected {p.hi-p.lo}.')
    with (folder/'cadence.csv').open('w',newline='',encoding='utf-8')as fp:
        csv.writer(fp).writerows([['frame','mad','pct_changed','mean_rgb','max_change'],*data.values()])
    for tag,frames in reads:strip(folder,tag,frames,bank,data)
    def plate(f):return folder/f'f{f:04}.png'
    for i,f in enumerate(plates):
        source=folder/f'decoded-{i:03}.png'
        with Image.open(source)as photo:assert photo.size==(p.width,p.height)
        os.replace(source,plate(f))
    quiet=[]
    for val,group in groupby(data.values(),key=lambda row:row[2]<.085):
        chunk=list(group)
        if val and len(chunk)>=7:quiet.append([max(p.lo,chunk[0][0]-1),chunk[-1][0]])
    high=sorted(data.values(),key=lambda x:-x[1])[:15]
    checks=dict(strict_decode='pass',frame_count=len(data),quiet_runs=quiet,
        most_change=[dict(frame=row[0],mean_absolute_delta=row[1],percent=row[2])for row in high],
        decoded_plates=plates)
    if p.hi==2700:
        # Seek before decoding, as a player would. Compare exact RGB against the
        # independent linear decode for key and inter frames, including the tail.
        seeked=[]
        for n in (120,634,1695,1956,2302,2598,2699):
            ts=f'{(n-p.lo)*1000000//FPS/1000000.:.6f}'
            pixels=run(FF+['-v','error','-xerror','-err_detect','explode','-ss',ts,'-threads','1',
                '-i',str(movie),'-map','0:v:0','-an','-vf',full,'-frames:v','1','-c:v','rawvideo',
                '-threads:v','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
            with Image.open(plate(n))as photo:
                if pixels!=photo.convert('RGB').tobytes():
                    raise ValueError(f'Random seek did not match the continuous decode at frame {n}.')
            seeked.append(n)
        checks['exact_random_seeks']=seeked
        signs=[]
        for n in (SIGN,2699):
            with Image.open(plate(n))as photo:
                bounds=box(photo);signs.append(bounds)
                assert abs(bounds['center'][0]-p.width/2)<=1.5 and abs(bounds['center'][1]-p.height/2)<=1.5
        checks.update(locked_mark=signs,tail_max_mad=max(data[n][1]for n in range(SIGN+1,p.hi)),
            tail_max_percent=max(data[n][2]for n in range(SIGN+1,p.hi)))
        if p.name=='final':
            detail_proof(plate,folder,items)
            with Image.open(plate(POSTER))as photo:
                photo.convert('RGB').save(D/'poster.jpg',quality=97,subsampling=0,optimize=True)
            checks['poster']=POSTER
    return checks,raw
def measure(p,movie,raw):
    guard.budget(D,10)
    x=np.fromfile(raw,dtype='<f4').reshape(-1,2)
    expected=(p.hi-p.lo)*SPF
    padding=len(x)-expected
    if padding not in range(1024):raise ValueError(f'Audio tail {padding} samples.')
    x=x[:expected]
    assert np.isfinite(x).all()
    report=levels(x)
    mono=x.mean(axis=1)
    report.update(samples_per_channel=len(x),trimmed_padding=padding,mono_lufs=loudness(mono))
    ebu=run(FF+['-loglevel','info','-threads','1','-i',str(movie),'-map','0:a:0',
           '-vn','-af','ebur128=peak=true','-f','null','-']).decode('utf-8',errors='replace').split('Summary:')[-1]
    (CACHE/(p.name+'-ebu.log')).write_text(ebu,'utf-8')
    for regex,key in [(r'\bI:\s*([-0-9.]+)\s+LUFS','r128_lufs'),(r'Peak:\s*([-0-9.]+)\s+dBFS','r128_peak')]:
        found=re.search(regex,ebu)
        if found:report[key]=float(found.group(1))
    watch=OUT/(p.name+'-check')
    sf.write(watch/'mono.wav',signal.resample_poly(mono,1,2),24000)
    sf.write(watch/'stereo.wav',signal.resample_poly(x,1,2,axis=0),24000)
    if p.hi==2700:
        sf.write(watch/'end.wav',signal.resample_poly(x[2380*SPF:],1,2,axis=0),24000)
        report['last_50ms_peak_dbfs']=float(db(np.max(abs(x[-2400:]))))
    print('Decoded audio '+json.dumps(report,indent=2),flush=True)
    if p.name!='challenge':
        if not -15.0<=report['lufs']<=-14.0 or report['true_peak_dbtp']>-1.2:
            raise ValueError('Check program loudness or AAC true peak before release.')
    return report,x
def inspect_film(p,movie):
    tech=inspect_file(p,movie)
    print('Codec '+json.dumps(tech,indent=2),flush=True)
    frames,raw=decode(p,movie)
    print('Quiet '+str(frames['quiet_runs']),flush=True)
    sound,x=measure(p,movie,raw)
    from evidence import inspect_hits
    hits=inspect_hits(p,x)
    return dict(stream=tech,visual=frames,audio=sound,contacts=hits)
if __name__=='__main__':
    from export import PLANS
    p=PLANS[sys.argv[1]]
    value=inspect_film(p,p.output)
    write(OUT/(p.name+'-recheck.json'),value)
