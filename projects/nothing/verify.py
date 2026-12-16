"""Independent decode and presentation checks. Call through the project queue."""
from common import *
import numpy as np
from PIL import Image,ImageDraw
import soundfile as sf
from scipy import signal
from delivery_video import FFMPEG,FFPROBE,F,read,sha,stream_info
import subprocess,json,struct,itertools,csv,tempfile
from fractions import Fraction
import re
from inspection import Boards,AngularRead,grain_probe,Correspondence

def quiet_decode(args):
    with tempfile.TemporaryFile(dir=D) as tmp:
        proc=subprocess.Popen([str(v) for v in args],stdout=subprocess.PIPE,stderr=tmp)
        try:
            yield proc.stdout
            proc.stdout.close()
            ret=proc.wait()
            tmp.seek(0)
            errors=tmp.read().decode('utf8','replace')
            if ret or errors.strip():raise RuntimeError('Decode errors\n'+errors[-2100:])
        finally:
            if proc.poll() is None:proc.kill();proc.wait()
def get_packet(f,n):
    x=f.read(n)
    if not x:return None
    if len(x)==n:return x
    b=bytearray(x)
    while len(b)<n:
        v=f.read(n-len(b))
        if not v:break
        b.extend(v)
    if len(b)!=n:raise RuntimeError(f'Truncated frame {len(b)} vs {n}')
    return bytes(b)

def boxes(movie):
    listing=[]
    colors=[]
    with open(movie,'rb') as f:
        offset=0
        while offset<movie.stat().st_size:
            f.seek(offset)
            header=f.read(8)
            if len(header)!=8:break
            n,t=struct.unpack('>I4s',header)
            if n==1:n=struct.unpack('>Q',f.read(8))[0]
            if n==0:n=movie.stat().st_size-offset
            t=t.decode('ascii','replace')
            listing.append(t)
            if t=='moov':
                data=f.read(n-8)
                k=data.find(b'colrnclx')
                if k>=0:colors=list(struct.unpack('>HHHB',data[k+8:k+15]))
            offset+=n
    return listing,colors
def presentation(movie,rate=60):
    data=read([FFPROBE,'-v','error','-select_streams','v:0','-show_packets','-show_entries','packet=pts,duration,flags','-of','json',str(movie)])
    rows=json.loads(data)['packets']
    packets=sorted(rows,key=lambda a:int(a['pts']))
    s=stream_info(movie)['streams'][0]
    unit=Fraction(s['time_base'])
    step=int(Fraction(1,rate)/unit)
    diffs=[i for i,row in enumerate(packets) if int(row['pts'])!=i*step or int(row['duration'])!=step]
    keys=[i for i,row in enumerate(packets) if 'K' in row.get('flags','')]
    return dict(count=len(rows),time_base=str(unit),step=step,unexpected=diffs,keys=keys)

def sps_values(movie,frame=0):
    """Inspect H.264 VUI inside the stream separately from the nclx atom."""
    args=[FFMPEG,'-nostdin','-v','info','-hide_banner','-xerror','-threads','1',
          '-ss',f'{frame/60.:.9f}','-i',str(movie),'-map','0:v:0','-an','-c:v','copy',
          '-frames:v','1','-bsf:v','trace_headers','-f','null','-']
    proc=subprocess.run(args,capture_output=True,check=True)
    data=proc.stderr.decode('utf8','replace')
    names=['profile_idc','level_idc','frame_mbs_only_flag','aspect_ratio_idc','video_full_range_flag',
           'colour_primaries','transfer_characteristics','matrix_coefficients','num_units_in_tick','time_scale']
    out={}
    for key in names:
        found=re.findall(r'\b'+key+r'\s+[^\n]*?=\s+(-?\d+)\s*$',data,re.MULTILINE)
        if found:out[key]=sorted({int(x) for x in found})
    return out

def audio_measures(movie):
    args=[FFMPEG,'-nostdin','-v','info','-hide_banner','-xerror','-threads','2','-i',str(movie),'-vn',
          '-filter_threads','1','-af','loudnorm=I=-14.6:LRA=7:TP=-1.2:print_format=json','-f','null','-']
    p=subprocess.run(args,capture_output=True,check=True)
    s=p.stderr.decode('utf8','replace')
    st=s.rfind('{');en=s.rfind('}')
    obs=json.loads(s[st:en+1])
    return {key:float(obs[key]) for key in ['input_i','input_lra','input_tp','input_thresh']}
def audio_sections(movie,prefix):
    raw=read(F+['-i',str(movie),'-vn','-ar','48000','-ac','2','-f','f32le','pipe:1'])
    x=np.frombuffer(raw,'<f4').reshape(-1,2)
    if prefix in ('draft','final'):
        import rhythm_check
        rhythm_check.measure(x,prefix)
    mono=x.mean(1)
    rms=np.sqrt(np.mean(x*x,axis=0))
    corr=float(np.corrcoef(x[:,0],x[:,1])[0,1])
    rate=16000
    compressed=signal.resample_poly(mono,1,3)
    for i,k in enumerate(range(0,len(compressed)-rate//2,15*rate)):
        sf.write(P/f'{prefix}-listen-{i}.wav',compressed[k:k+15*rate],rate)
    stereo=signal.resample_poly(x[-6*48000:],1,2,axis=0)
    sf.write(P/f'{prefix}-stereo-end.wav',stereo,24000)
    report=[]
    for a,b in [(0,2.),(13.9,15.9),(29.7,30.9),(42.7,43.2),(43.2,44.),(44.,44.7),(44.7,45.)]:
        q=x[round(a*48000):round(b*48000)]
        if len(q):
            report.append([a,b,float(20*np.log10(1e-10+np.sqrt(np.mean(q*q))))])
    return dict(decoded_samples=int(len(x)),left_rms=float(rms[0]),right_rms=float(rms[1]),correlation=corr,mono_rms=float(np.sqrt(np.mean(mono*mono))),segments_db=report)
def cadence(movie,prefix,frames=2700,offset=0):
    w=320;h=180
    line=['frame','mean_abs','changed_22','max_abs','luma']
    values=[]
    overview=set(range(0,frames,11 if offset else 60))
    if not offset:overview.update([34,111,165,255,353,450,476,544,622,724,803,895,902,1017,1089,1138,1225,1321,1521,1622,1729,1832,1901,2002,2050,2113,2222,2284,2429,2466,2526,2588,2699])
    overview=sorted(k for k in overview if k<frames)
    index={k:i for i,k in enumerate(overview)}
    cols=6;tw=272;th=153;rows=(len(overview)+cols-1)//cols
    page=Image.new('RGB',(cols*tw,rows*(th+20)),(24,27,34));pen=ImageDraw.Draw(page)
    joins=Boards(prefix,offset,offset+frames)
    angle=AngularRead(prefix) if not offset else None
    args=F+['-err_detect','explode','-i',str(movie),'-an','-sws_flags','bilinear',
            '-vf',f'scale={w}:{h}:flags=bilinear:in_color_matrix=bt709:in_range=tv:out_range=pc',
            '-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','pipe:1']
    last=None
    for pipe in quiet_decode(args):
        while True:
            data=get_packet(pipe,w*h*3)
            if data is None:break
            i=len(values)
            rgb=np.frombuffer(data,np.uint8).reshape((h,w,3))
            joins.add(i+offset,rgb)
            if angle:angle.add(i+offset,rgb)
            if last is None:diff=np.zeros((h,w,3),'i2')
            else:diff=np.abs(rgb.astype('i2')-last)
            a=float(diff.mean())
            b=float((np.max(diff,axis=2)>=22).mean())
            l=float(np.dot(rgb.mean((0,1)),[.2126,.7152,.0722]))
            values.append([i+offset,round(a,5),round(b,6),int(diff.max()),round(l,2)])
            last=rgb
            if i in index:
                row,col=divmod(index[i],cols)
                x=col*tw;y=row*(th+20)
                page.paste(Image.fromarray(rgb).resize((tw,th),Image.Resampling.LANCZOS),(x,y))
                pen.text((x+4,y+th+3),f'{i+offset:04d}   {(i+offset)/60:6.3f}s',fill=(219,226,240))
            if i%240==0:guard.budget(D,10)
    with open(P/f'{prefix}-delta.csv','w',encoding='utf8',newline='') as fp:
        c=csv.writer(fp);c.writerow(line);c.writerows(values)
    page.save(P/f'{prefix}-overview.jpg',quality=95,subsampling=0)
    joins.finish()
    play=angle.finish() if angle else None
    # The low-resolution scan detects possible holds, not source duplication.
    prepared=[(529,579),(939,998),(1036,1068),(1740,1775),(2080,2185),(2561,2699)]
    held=[]
    for flag,rows in itertools.groupby(values[1:],key=lambda q:q[1]<.04):
        rows=list(rows)
        if not flag or len(rows)<2:continue
        i,j=rows[0][0]-1,rows[-1][0]
        expected=any(i>=a-3 and j<=b+3 for a,b in prepared)
        held.append(dict(start=i,end=j,expected=expected))
    flashes=[q[0] for q,prev,next in zip(values[1:-1],values,values[2:]) if abs(q[4]-prev[4])>55 and abs(q[4]-next[4])>55]
    return dict(frames=len(values),holds=held,isolated_luma_spikes=flashes,angle=play,
                maximum_delta=max(q[1] for q in values),tail_delta=max((q[1] for q in values if q[0]>2588),default=None),
                exact_repeats=[q[0] for q in values[1:] if q[3]==0 and q[0]<2588])
def selected(movie,frames):
    s=stream_info(movie)['streams'][0]
    w,h=int(s['width']),int(s['height'])
    samples=sorted(set(frames))
    predicate='+'.join(f'eq(n\\,{i})' for i in samples)
    vf=f'select={predicate},scale=iw:ih:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int'
    args=F+['-i',str(movie),'-an','-vf',vf,'-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','pipe:1']
    for pipe in quiet_decode(args):
        for i in samples:
            data=get_packet(pipe,w*h*3)
            if data is None:raise EOFError(f'Missing frame {i}')
            yield i,np.frombuffer(data,np.uint8).reshape((h,w,3))
        if pipe.read(1):raise RuntimeError('Unexpected trailing picture')
def single(movie,frame):
    s=stream_info(movie)['streams'][0]
    w,h=int(s['width']),int(s['height'])
    vf='scale=iw:ih:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=accurate_rnd+full_chroma_int'
    data=read(F+['-ss',f'{frame/60.:.9f}','-i',str(movie),'-an','-vf',vf,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','pipe:1'])
    return np.frombuffer(data,np.uint8).reshape(h,w,3)
def visible(rgb):
    h,w=rgb.shape[:2]
    base=np.median(rgb[:32,:32],axis=(0,1))
    mark=np.max(abs(rgb-base),axis=-1)>56
    y,x=np.where(mark)
    return dict(bounds=[int(x.min()),int(y.min()),int(x.max()),int(y.max())],
            offset=[float(x.min()+x.max()+1-w)*.5,float(y.min()+y.max()+1-h)*.5],base=base.tolist())
def crops(movie,native,poster,prefix):
    entries=json.loads((D/'details.json').read_text(encoding='utf8'))
    points={f:(x,y) for f,x,y in entries}
    tilt=[1814,1837,1858,1895,1916,1937,1982,2002,2013]
    keep=[0,899,900,915,931,1094,1095,1304,1312,1313,1317,1349,1350,1517,1518,1735,1799,1800,1837,1916,2002,2223,poster,2444,2588,2699]
    readable=[547,978,1033,2113]
    small=Image.new('RGB',(783,441),(33,42,61))
    anchors=Correspondence(prefix)
    frames=set(points).union(keep,tilt,readable,anchors.required)
    cols=3;tw=456;th=254
    rows=(len(entries)+cols-1)//cols
    page=Image.new('RGB',(cols*(tw+2),rows*(th+22)),(25,27,31))
    pen=ImageDraw.Draw(page);j=0;summary={'texture':[]};seams={}
    for f,rgb in selected(movie,frames):
        anchors.add(f,rgb)
        h,w=rgb.shape[:2];im=Image.fromarray(rgb)
        if f in readable:
            i=readable.index(f)
            tile=im.resize((390,219),Image.Resampling.LANCZOS)
            small.paste(tile,((i%2)*393,(i//2)*222))
        if f in tilt:summary['texture'].append(grain_probe(rgb,f))
        if f in keep:
            im.save(P/f'{prefix}-{f}.jpg',quality=97,subsampling=0)
        if f==poster:
            path=(D/'poster.jpg') if native else (P/'poster-choice.jpg')
            im.save(path,quality=97,subsampling=0)
            summary['poster']=dict(frame=f,nbytes=path.stat().st_size,sha256=sha(path))
        if f in [899,900,1799,1800]:seams[f]=rgb.copy()
        if f==2588:
            stamp=rgb.copy()
            summary['identity']=visible(rgb)
        if f==2699:
            summary['last_identity']=visible(rgb)
            delta=np.abs(rgb.astype('i2')-stamp)
            summary['hold']={'mean_encoded_difference':float(delta.mean()),'larger_than_12':float((delta>12).mean())}
        if f in points:
            x,y=points[f]
            cx=round(w*x/1920.);cy=round(h*y/1080.)
            left=max(0,min(w-tw,cx-tw//2));top=max(0,min(h-th,cy-th//2))
            row,col=divmod(j,cols);j+=1
            qx=col*(tw+2);qy=row*(th+22)
            page.paste(im.crop((left,top,left+tw,top+th)),(qx,qy))
            pen.text((qx+4,qy+th+3),f'{f:04d}   ({x}, {y})',fill=(219,226,240))
    summary['anchors']=anchors.finish()
    small.save(P/f'{prefix}-read-390.png')
    page.save(P/f'{prefix}-detail.jpg',quality=97,subsampling=0)
    checks={}
    for f in [900,1800]:
        snap=single(movie,f)
        d=np.abs(snap.astype('i2')-seams[f])
        checks[str(f)]=dict(mean=float(d.mean()),maximum=int(d.max()))
    summary['seek_check']=checks
    return summary
def audit(movie,native=False,poster=2286):
    name='final' if native else 'draft'
    src=stream_info(movie,packets=True)
    v=src['streams'][0];a=src['streams'][1]
    require=[]
    def check(test,note):
        if not test:require.append(note)
    box,color=boxes(movie)
    stamps=presentation(movie)
    report=dict(name=movie.name,nbytes=movie.stat().st_size,sha256=sha(movie),duration=float(src['format']['duration']),
                boxes=box,colr=color,packets=stamps)
    fields=['codec_name','profile','width','height','pix_fmt','level','color_range','color_space',
            'color_transfer','color_primaries','sample_aspect_ratio','field_order','r_frame_rate','avg_frame_rate',
            'duration','duration_ts','time_base','start_pts','nb_read_packets','sample_rate','channels','bit_rate']
    report['video']={k:v[k] for k in fields if k in v}
    report['audio']={k:a[k] for k in fields if k in a}
    check(box.index('moov')<box.index('mdat'),'the moov atom does not precede the media')
    check(color==[1,1,1,0],'container color primaries, matrix, transfer or range')
    check(v['codec_name']=='h264' and v['profile']=='High','video codec')
    check(v['field_order']=='progressive' and v['pix_fmt']=='yuv420p','scan or format')
    check(v.get('sample_aspect_ratio')=='1:1','non-square pixel')
    check((v['width'],v['height'])==((1920,1080) if native else (1280,720)),'dimensions')
    check(v['color_range']=='tv' and all(v.get(k)=='bt709' for k in ['color_transfer','color_primaries','color_space']),'coded color')
    check(v['avg_frame_rate']=='60/1' and v['r_frame_rate']=='60/1','frame rate')
    check(float(v['duration'])==45. and float(a['duration'])==45. and report['duration']==45.,'duration')
    check(v['start_pts']==0 and a['start_pts']==0,'stream offset')
    check(a['codec_name']=='aac' and int(a['sample_rate'])==48000 and int(a['channels'])==2,'audio codec')
    check(stamps['count']==2700 and not stamps['unexpected'],'video PTS')
    check(set([0,900,1800]).issubset(stamps['keys']),'chapter starts')
    report['h264_vui']={str(f):sps_values(movie,f) for f in [0,900,1800]}
    required={'profile_idc':[100],'frame_mbs_only_flag':[1],'video_full_range_flag':[0],
              'colour_primaries':[1],'transfer_characteristics':[1],'matrix_coefficients':[1]}
    check(all(all(s.get(k)==val for k,val in required.items()) for s in report['h264_vui'].values()),'H.264 VUI or scan')
    check(movie.stat().st_size<85*(2**20),'file size')
    print('Basic stream checks',require,flush=True)
    report['levels']=audio_measures(movie)
    report['ears']=audio_sections(movie,name)
    check(45*48000<=report['ears']['decoded_samples']<45*48000+1024,'decoded audio length')
    check(-15.<=report['levels']['input_i']<=-14.,'integrated level')
    check(report['levels']['input_tp']<=-1.2,'true peak')
    print('Actual AAC',report['levels'],flush=True)
    report['cadence']=cadence(movie,name)
    import rhythm_check
    report['pace']=rhythm_check.render(name)
    check(report['cadence']['frames']==2700,'decoded frame count')
    report['inspection']=crops(movie,native,poster,name)
    lock=report['inspection']['last_identity']
    check(max(abs(q) for q in lock['offset'])<=2.,'closing position')
    check(all(q['maximum']==0 for q in report['inspection']['seek_check'].values()),'seeking a join')
    import mix
    matches=mix.evidence(movie,mix.score(),D/'matches.json' if native else P/'draft-matches.json')
    report['contacts']={k:sum(r['evidence']==k for r in matches) for k in ['match','weak','ambiguous']}
    report['problems']=require
    (P/f'{name}-check.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf8')
    print('Measured',movie.name,report['nbytes'],report['sha256'],report['cadence']['frames'],lock,require,flush=True)
    if require:raise ValueError(require)
    return report

def study(a,b):
    optical=P/'optical-preview.mp4'
    alternate=P/'alternate-manta.mp4'
    result={}
    for key,movie in [('optics',optical),('alternative',alternate)]:
        result[key]=dict(audio=audio_measures(movie),ears=audio_sections(movie,key),packets=presentation(movie))
        assert result[key]['packets']['count']==b-a and not result[key]['packets']['unexpected']
    result['vui']=sps_values(optical)
    result['cadence']=cadence(optical,'optics',b-a,a)
    assert result['cadence']['frames']==b-a
    (P/'optical-check.json').write_text(json.dumps(result,indent=2),encoding='utf8')
    print('Study',[(k,result[k]['audio']) for k in ['optics','alternative']],result['vui'],flush=True)

if __name__=='__main__':
    native='native' in sys.argv
    audit(D/('final.mp4' if native else 'preview.mp4'),native)
