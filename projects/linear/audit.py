"""Decode, seek and inspect the actual H.264 / AAC deliveries. No UI or network."""
from master import *
from foley import listen
import align
import itertools,math,csv
from PIL import Image,ImageDraw

SCREEN=320
DOWNSCALE='scale=320:180:flags=area:in_color_matrix=bt709:in_range=tv:out_range=full,format=bgr24'
NATIVE='scale=iw:ih:flags=accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=full,format=bgr24'
KEYS=[942,1530,1608,2238,2520,2592]
NORM='Rec.709'
NAME='Next Stop, Harbor'

def sha_rows(rows):
    return hashlib.sha256('\n'.join(str(x) for x in rows).encode()).hexdigest()
def packet_report(file,expected,master=False):
    data=json.loads(run(['ffprobe','-v','error','-show_packets','-show_data_hash','sha256','-show_entries',
                    'packet=stream_index,pts,dts,duration,flags,data_hash','-of','json',file]))
    streams={k:[r for r in data['packets'] if r['stream_index']==k] for k in (0,1)}
    v,a=streams[0],streams[1]
    assert len(v)==expected,(file,len(v),expected)
    assert sorted(k['pts'] for k in v)==list(range(0,1000*expected,1000))
    assert all(k['duration']==1000 for k in v)
    errs=[(p['dts'],q['dts']) for p,q in itertools.pairwise(v) if q['dts']!=p['dts']+1000]
    assert not errs,errs[:6]
    assert all(p['pts']==p['dts'] and q['pts']==p['pts']+p['duration'] for p,q in itertools.pairwise(a))
    last=a[-1]['pts']+a[-1]['duration']
    assert abs(last-expected*SPF)<=1,(last,expected*SPF)
    ordered=sorted(v,key=lambda p:p['pts'])
    keys=[p['pts']//1000 for p in ordered if 'K' in p['flags']]
    if master:assert all(k in keys for k in KEYS),keys
    out=dict(video_frames=len(v),audio_packets=len(a),last_audio_sample=last,
             audio_priming_pts=a[0]['pts'],first_picture_dts=v[0]['dts'],first_picture_pts=ordered[0]['pts'],
             packet_step=1000,keyframes=keys,audio_packet_sha=sha_rows([p['data_hash'] for p in a]),
             common_picture_sha=sha_rows([p['data_hash'] for p in ordered[:BRANCH]]),
             closing_picture_sha=sha_rows([p['data_hash'] for p in ordered[BRANCH:]]))
    return out

def mp4_headers(path):
    atoms=[]
    with path.open('rb') as f:
        while head:=f.read(8):
            length=int.from_bytes(head[:4],'big')
            key=head[4:].decode('ascii','replace')
            atoms.append(key)
            if length==0:break
            if length==1:
                length=int.from_bytes(f.read(8),'big')-8
            if length<8:raise ValueError((length,key))
            f.seek(length-8,1)
    assert atoms.index('moov')<atoms.index('mdat')
    return atoms

def raw_cmd(file,vf=DOWNSCALE,start=None,limit=None):
    cmd=work(['-xerror','-err_detect','explode'])
    if start is not None:cmd+=['-ss',f'{max(0.,(start-.01)/FPS):.9f}']
    cmd+=['-i',str(file),'-map','0:v:0','-an','-sn','-dn','-vf',vf]
    if limit is not None:cmd+=['-frames:v',str(limit)]
    cmd+=['-threads:v','1','-fps_mode','passthrough','-pix_fmt','bgr24','-f','rawvideo','pipe:1']
    return cmd

def pictures(cmd,width=SCREEN):
    h=width*9//16
    stride=width*h*3
    err=OUT/'last-decode.log'
    with err.open('wb') as log:
        proc=subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=log,bufsize=2**20,env=ENV)
        try:
            n=0
            while True:
                data=proc.stdout.read(stride)
                if not data:break
                assert len(data)==stride,(len(data),stride)
                yield np.frombuffer(data,'u1').reshape(h,width,3)
                n+=1
                if n%180==0:guard.budget(P,10)
            code=proc.wait(timeout=120)
            log.flush()
            if code:raise RuntimeError('Decode failed: '+err.read_text(encoding='utf-8',errors='replace')[-1250:])
        finally:
            proc.stdout.close()
            if proc.poll() is None:proc.terminate()
            proc.wait()

def jpeg(name,frame,quality=95):
    args=[cv.IMWRITE_JPEG_QUALITY,quality]
    if hasattr(cv,'IMWRITE_JPEG_SAMPLING_FACTOR'):
        args+=[cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444]
    file=Path(name) if str(name).endswith('.jpg') else OUT/(str(name)+'.jpg')
    assert cv.imwrite(str(file),frame,args),file

def wall(name,tiles,cols=4,width=304,labels=None):
    h=round(width*9/16);gap=6
    rows=math.ceil(len(tiles)/cols)
    paper=np.full((rows*(h+gap+17)+gap,cols*(width+gap)+gap,3),239,'u1')
    for i,(frame,pic) in enumerate(tiles):
        x=gap+(i%cols)*(width+gap);y=gap+(i//cols)*(h+gap+17)
        if pic.shape[:2]!=(h,width):pic=cv.resize(pic,(width,h),interpolation=cv.INTER_AREA)
        paper[y:y+h,x:x+width]=pic
        tag=str(frame)
        if labels:tag+='   '+labels.get(frame,'')
        cv.putText(paper,tag,(x+4,y+h+13),cv.FONT_HERSHEY_SIMPLEX,.366,(53,53,53),1,cv.LINE_AA)
    jpeg(name,paper,95)

def groups(mask,minimum=4):
    a=np.where(np.diff(np.r_[False,mask,False].astype('i1')))[0]
    return [[int(u),int(v-1)] for u,v in a.reshape(-1,2) if v-u>=minimum]

def scoring_boards(file,offset,count,step,keep):
    """Local review pages pair deliberate frame samples with their decoded sound.
    Six strips span the full cut. The short code trial has double sampling density.
    """
    clips=samples(str(file),HZ,2)
    cue_data=json.loads((P/'cues.json').read_text(encoding='utf-8'))
    cues=[int(row['frame']) for row in cue_data]
    duration=40*step
    for k,start in enumerate(range(0,count,duration)):
        stop=min(start+duration,count);width=228;height=128;gap=5;strip=21
        rows=math.ceil((stop-start)/step/5)
        bank=np.full(((height+strip+gap)*rows+gap,(width+gap)*5+gap,3),245,'u1')
        for i,local in enumerate(range(start,stop,step)):
            u=local+offset;v=min(u+step,count+offset)
            center=(u+v)//2
            x=gap+(i%5)*(width+gap);y=gap+(i//5)*(height+strip+gap)
            bank[y:y+height,x:x+width]=cv.resize(keep[center],(width,height),interpolation=cv.INTER_AREA)
            baseline=y+height+10
            frame_audio=clips[local*SPF:(v-offset)*SPF,:].mean(axis=1)
            n=width-41
            if len(frame_audio)>=n:
                bins=len(frame_audio)//n
                vpk=np.max(np.abs(frame_audio[:bins*n].reshape(n,bins)),axis=1)
                bars=np.clip(np.round(vpk*13),1,9).astype('i4')
                for j,e in enumerate(bars):
                    bank[baseline-e:baseline+e,x+40+j]=(166,124,80)
            cv.putText(bank,str(center),(x+1,baseline+4),cv.FONT_HERSHEY_SIMPLEX,.343,(53,53,53),1,cv.LINE_AA)
            for f in cues:
                if u<=f<v:
                    px=x+40+round(n*(f-u)/(v-u))
                    cv.line(bank,(px,baseline-8),(px,baseline+8),(44,84,232),2,cv.LINE_AA)
        stem=file.stem+'-pass'+str(k)
        jpeg(stem,bank,95)
        sf.write(str(OUT/(stem+'.wav')),signal_small(clips[start*SPF:stop*SPF]),24000,subtype='PCM_16')

def decode(file,count,offset=0,search=False):
    title=file.stem
    plan=json.loads((P/'edit.json').read_text(encoding='utf-8'))
    change=[n['sample'] for n in plan if offset<=n['sample']<offset+count]
    captures=[n['readable'] for n in plan if offset<=n.get('readable',-1)<offset+count]
    names={n['sample']:n['kind'] for n in plan}
    overview=[*range(offset+14,offset+count,60 if count>1000 else 12),offset+count-1]
    points=[72,108,193,319,377,567,612,634,679,698,738,762,781,805,818,846,852,
            922,938,1032,1131,1164,1323,1536,1608,1936,2061,2076,2238,
            2294,2306,2349,2437,2443,2492,2520,2547,2592]
    zooms=[[f+i for i in (-8,-3,-1,0,1,3,8)] for f in points if offset+8<=f<offset+count-8]
    wanted=set(change+captures+overview+[i for row in zooms for i in row])
    step=12 if count==TOTAL else 6
    paired=title in ('scored-change','preview','final')
    if paired:
        wanted.update((u+min(u+step,offset+count))//2 for u in range(offset,offset+count,step))
    seek=[*KEYS]
    if count==TOTAL and search:
        seek=[0,941,942,1530,1607,1608,2237,2238,2519,2520,2591,2592,2699]
    elif count==TOTAL:seek=[558,1590,2412,2592]
    else:seek=[1,231,count-1]
    wanted.update([offset+f for f in seek])
    delta=[];keep={};old=None
    t=time.perf_counter()
    for i,pic in enumerate(pictures(raw_cmd(file))):
        if i+offset in wanted:keep[i+offset]=pic.copy()
        gray=cv.cvtColor(pic,cv.COLOR_BGR2GRAY)
        if old is None:delta.append([0.,0.,0])
        else:
            dif=cv.absdiff(gray,old)
            delta.append([round(cv.mean(dif)[0],5),round(cv.countNonZero(cv.compare(dif,13,cv.CMP_GT))/gray.size,6),int(cv.minMaxLoc(dif)[1])])
        old=gray
    assert len(delta)==count,(len(delta),count)
    seconds=round(time.perf_counter()-t,2)
    print(file.name,'strict decode',len(delta),'in',seconds,'s',flush=True)
    byframe=np.array(delta)
    low=groups(byframe[:,1]<.0004,10)
    spikes=sorted([int(i) for i in np.argsort(byframe[:,0])[-12:]])
    held=None
    if count==TOTAL:
        held=float(byframe[FREEZE+1:,1].max())
        assert held<.0035,held
    with (OUT/(title+'-picture.csv')).open('w',newline='',encoding='utf-8') as fp:
        wr=csv.writer(fp)
        wr.writerow(['frame','mean_luma_change','fraction_above_13','max_luma_change'])
        for i,row in enumerate(delta):wr.writerow([i+offset,*row])
    wall(title+'-overview',[(f,keep[f]) for f in overview],cols=5,width=240)
    wall(title+'-beats',[(f,keep[f]) for f in change],cols=4 if count==TOTAL else 3,width=320,labels=names)
    wall(title+'-reads',[(f,keep[f]) for f in captures],cols=4 if count==TOTAL else 3,width=288)
    if paired:scoring_boards(file,offset,count,step,keep)
    for i,start in enumerate(range(0,len(zooms),7)):
        wall(title+'-gestures'+str(i),[(f,keep[f]) for row in zooms[start:start+7] for f in row],cols=7,width=193)
    events=[]
    for f in seek:
        ref=keep[f+offset]
        result=list(pictures(raw_cmd(file,start=f,limit=1)))
        assert len(result)==1
        error=float(cv.mean(cv.absdiff(ref,result[0]))[0])
        events.append([f,round(error,4)])
        assert np.array_equal(ref,result[0]),(f,error)
    print('Matched',len(events),'seeks',flush=True)
    return dict(strict_frames=len(delta),decode_s=seconds,low_activity=low,largest_changes=spikes,
                stable_tail_max_changed_fraction=held,seek_errors=events)

def native_selection(file,indices):
    indices=sorted(set(indices))
    select='select='+'+'.join(r'eq(n\,'+str(i)+')' for i in indices)
    k=-1
    for k,value in enumerate(pictures(raw_cmd(file,vf=select+','+NATIVE),1920)):
        yield indices[k],value
    assert k+1==len(indices)
def closing_bounds(pic):
    mask=cv.compare(cv.cvtColor(pic,cv.COLOR_BGR2GRAY),222,cv.CMP_LT)
    x,y,w,h=cv.boundingRect(mask)
    at=[x+w*.5,y+h*.5]
    assert 147<w<330 and 140<h<330,(x,y,w,h)
    assert abs(at[0]-960)<=2.5 and abs(at[1]-540)<=2.5,at
    return dict(bbox=[x,y,w,h],center=at)
def band(name,pieces):
    """Keep the geometry of each strip and label it outside the decoded image."""
    hh,ww=pieces[0][1].shape[:2]
    rows=math.ceil(len(pieces)/2)
    ph,pw=hh+23,ww+7
    result=np.full((ph*rows+7,pw*2+7,3),235,'u1')
    for i,(f,pic) in enumerate(pieces):
        x,y=7+pw*(i%2),7+ph*(i//2)
        result[y:y+hh,x:x+ww]=pic
        cv.putText(result,str(f),(x+2,y+hh+13),cv.FONT_HERSHEY_SIMPLEX,.35,(51,51,51),1,cv.LINE_AA)
    jpeg(name,result,97)
def native_checks(file,editorial=False):
    title=file.stem
    if editorial:
        indices=[2520,2544,2560,2578,2591,2592,2699]
        board=[]
    else:
        points=json.loads((P/'details.json').read_text(encoding='utf-8'))
        indices=[POSTER,1994,2148,2390,2592,2699]
        syntax=(715,731,741,747,755,762,768,774,784,793,801,809,815,821,827,833,839,845,851,852)
        words=(2291,2294,2296,2298,2302,2306,2423,2428,2431,2434,2437,2440,2443,2446,2449,2453)
        edit_tiles=[];end_tiles=[]
        indices.extend(syntax+words)
        crop={}
        board=[]
        for i,(f,x,y) in enumerate(points):
            for d in (-4,-1,0,1,4):
                t=f+d
                crop[t]=(f,x,y,d)
                indices.append(t)
    report={}
    for f,pic in native_selection(file,indices):
        if f==2592 or f==2699:
            report['mark_'+str(f)]=closing_bounds(pic)
            writepng(title+'-closing'+str(f),pic[374:706,794:1126])
        if editorial:
            board.append((f,pic[321:759,571:1349].copy()))
        else:
            if f in (1994,2148,2390):jpeg('candidate'+str(f),pic,97)
            if f in syntax:
                edit_tiles.append((f,cv.resize(pic[264:774,100:1820],(860,255),interpolation=cv.INTER_AREA)))
            if f in words:
                end_tiles.append((f,pic[167:383,602:1322].copy()))
            if f==POSTER:
                jpeg(P/'poster.jpg',pic,97)
                report.update(poster_frame=f,poster_bytes=(P/'poster.jpg').stat().st_size,poster_sha256=file_sha(P/'poster.jpg'))
            if f in crop:
                _,x,y,d=crop[f]
                x=np.clip(x,144,1776);y=np.clip(y,81,999)
                board.append((f,pic[y-81:y+81,x-144:x+144].copy()))
    if editorial:wall(title+'-identity',board,3,360)
    else:
        for i in range(3):wall(title+'-windows-'+str(i),board[25*i:25*i+25],5,288)
        band(title+'-lift',edit_tiles[:10]);band(title+'-landing',edit_tiles[10:])
        band(title+'-lettering',end_tiles)
    return report

def media_summary(file,full=True):
    info=streaminfo(file)
    v,a=info['streams']
    tags=info['format']['tags']
    if full:
        assert tags['title']==NAME
        assert 'Soularflair' in tags['comment'] and 'OpenAI' in tags['comment']
        assert 'D:\\' not in str(tags) and 'E:\\' not in str(tags)
        assert v['width']==1920 and v['height']==1080
    assert int(a['sample_rate'])==48000 and int(a['channels'])==2
    assert a['codec_name']=='aac' and a['channel_layout']=='stereo' and int(a['start_pts'])==0
    assert int(a['bit_rate'])>210000
    return dict(name=file.name,sha256=file_sha(file),bytes=file.stat().st_size,
                mp4_atoms=mp4_headers(file),video={k:v[k] for k in (
                'codec_name','profile','level','width','height','sample_aspect_ratio','pix_fmt','field_order',
                'color_space','color_primaries','color_range','color_transfer','time_base','avg_frame_rate',
                'r_frame_rate','start_pts','duration','nb_frames','bit_rate','extradata_hash')},
                audio={k:a[k] for k in ('codec_name','profile','sample_rate','channels','channel_layout',
                'bit_rate','time_base','start_pts','duration')})
def audio_proof(file,brief=False):
    guard.budget(P,10)
    s=measure(file)
    data=samples(str(file),HZ,2)
    if brief:
        v=signal_small(data)
        sf.write(str(OUT/(file.stem+'-mono.wav')),v,24000,subtype='PCM_16')
        return dict(encoded=s)
    s['frames']=len(data)
    if file.name=='final.mp4':out=P/'matches.json'
    else:out=OUT/(file.stem+'-matches.json')
    matches=align.probe(file,out)
    if file.name!='public-share.mp4':
        listen(data,file.stem+'-decoded')
        sf.write(str(OUT/(file.stem+'-mono.wav')),signal_small(data),24000,subtype='PCM_16')
    strong=[k for k in matches if k['evidence']=='match']
    unresolved=[[k['frame'],k['evidence']] for k in matches if k['evidence']!='match']
    return dict(encoded=s,confirmed=len(strong),residuals=unresolved,
                maximum_confirmed_delay_ms=max(abs(k['delay_ms']) for k in strong))
def signal_small(x):
    from scipy.signal import resample_poly
    return resample_poly(x.mean(axis=1),1,2)
def inspect(file,editorial=False):
    file=Path(file)
    full=file.name in ('final.mp4','public-share.mp4')
    count,offset=(TOTAL,0) if full or file.name=='preview.mp4' else (PROOF[1]-PROOF[0],PROOF[0])
    guard.budget(P,10)
    result=media_summary(file,full)
    result['packet_report']=packet_report(file,count,full)
    result['decode']=decode(file,count,offset,search=full)
    result['sound']=audio_proof(file,count!=TOTAL)
    if full:
        from signaling import verify
        result['native']=native_checks(file,editorial)
        result['color_signaling']=verify(file)
    write_json(OUT/(file.stem+'-verification.json'),result)
    print('Measured',file.name,result['bytes'],result['sound'],result.get('native',{}),flush=True)
    if full:
        x=result['sound']['encoded']
        assert -15.0<=x['i']<=-14.0 and x['tp']<=-1.2,x
    return result
def compare():
    files=[json.loads((OUT/(stem+'-verification.json')).read_text(encoding='utf-8')) for stem in ('final','public-share')]
    a,b=[f['packet_report'] for f in files]
    assert a['common_picture_sha']==b['common_picture_sha']
    assert a['closing_picture_sha']!=b['closing_picture_sha']
    assert a['audio_packet_sha']==b['audio_packet_sha']
    print('Editions share all audio and the first',BRANCH,'video packets',flush=True)
def ready():
    inspect(P/'final.mp4')
    inspect(P/'public-share.mp4',True)
    compare()
if __name__=='__main__':
    for name in sys.argv[1:] or ['native']:
        if name=='native':ready()
        elif name=='compare':compare()
        else:inspect(P/name,name=='public-share.mp4')

