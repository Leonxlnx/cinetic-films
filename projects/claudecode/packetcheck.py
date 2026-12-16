"""Independent colour and timing checks for the MP4 container and H.264 stream."""
from delivery import *
import struct

CICP=dict(color_range='tv',color_space='bt709',color_transfer='bt709',color_primaries='bt709')
LOG=['-hide_banner','-v','error']
def digest(path):
    with open(path,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def run(cmd,source=None):
    res=subprocess.run(cmd,input=source,capture_output=True)
    if res.returncode:
        raise RuntimeError(f'{cmd[0]} returned {res.returncode}\n'+res.stderr.decode('utf8','replace')[-1900:])
    return res.stdout
def ffprobe(path,*args,source=None):
    opts=['-f','h264'] if source is not None else []
    return json.loads(run(['ffprobe',*LOG,'-threads','2',*opts,*args,'-of','json',str(path)],source))
def sound_id(path):
    val=run(['ffmpeg',*LOG,'-nostdin','-threads','1','-i',str(path),
            '-map','0:a:0','-c:a','copy','-f','hash','-hash','sha256','pipe:1'])
    return val.decode('ascii').strip().split('=')[-1].lower()

def blocks(blob,start=0,end=None):
    if end is None:end=len(blob)
    i=start
    while i<end:
        assert i+8<=end,(i,end)
        n,k=struct.unpack_from('>I4s',blob,i)
        offset=8
        if n==1:n=struct.unpack_from('>Q',blob,i+8)[0];offset=16
        if n==0:n=end-i
        if not offset<=n<=end-i:raise ValueError((k,i,n,end))
        yield k,i+offset,i+n
        i+=n

def tables(movie):
    # Paths end at a visual sample entry within the sample description box.
    # Skip each layer's real byte count. Never search arbitrary payload for
    # a sequence of four characters.
    def walk(start,end,path):
        for k,a,b in blocks(movie,start,end):
            if k!=path[0]:continue
            if len(path)==1:yield a,b
            else:yield from walk(a,b,path[1:])
    for stsd,end in walk(0,len(movie),[b'trak',b'mdia',b'minf',b'stbl',b'stsd']):
        count=struct.unpack_from('>I',movie,stsd+4)[0]
        entries=list(blocks(movie,stsd+8,end))
        assert count==len(entries)
        for tag,p0,p1 in entries:
            if tag not in (b'avc1',b'avc3'):continue
            width,height=struct.unpack_from('>HH',movie,p0+24)
            selected=dict(entry=tag.decode('ascii'),width=width,height=height)
            for atom,a,b in blocks(movie,p0+78,p1):
                if atom==b'colr':
                    code,cp,tf,matrix=struct.unpack_from('>4sHHH',movie,a)
                    selected['cicp']=[code.decode('ascii'),cp,tf,matrix,movie[a+10]>>7 if b>a+10 else None]
                elif atom==b'pasp':
                    selected['sar']=list(struct.unpack_from('>II',movie,a))
                elif atom==b'avcC':
                    selected['avcc']=[movie[a],movie[a+1],movie[a+3]]
            yield selected

def mp4(path):
    path=Path(path)
    end=path.stat().st_size
    order=[]
    data=None
    with path.open('rb') as src:
        cursor=0
        while cursor<end:
            src.seek(cursor)
            n,k=struct.unpack('>I4s',src.read(8))
            off=8
            if n==1:n=struct.unpack('>Q',src.read(8))[0];off=16
            if n==0:n=end-cursor
            assert off<=n<=end-cursor
            order.append(k.decode('latin1'))
            if k==b'moov':
                assert n<16*1024*1024
                data=src.read(n-off)
            cursor+=n
    assert data is not None and order.index('moov')<order.index('mdat')
    return dict(order=order,video=list(tables(data)),faststart=True)

def clock(path,index,stock=None):
    rows=ffprobe(path,'-show_entries','packet=stream_index,pts,dts,duration,size,flags:packet_side_data=side_data_type,skip_samples,discard_padding')['packets']
    audio=[p for p in rows if p['stream_index']==index['audio']]
    assert len(audio)>1
    assert all(int(b['pts'])==int(a['pts'])+int(a['duration']) for a,b in zip(audio,audio[1:]))
    start=int(audio[0]['pts'])
    skip=sum(int(d.get('skip_samples',0)) for d in audio[0].get('side_data_list',[]))
    end=int(audio[-1]['pts'])+int(audio[-1]['duration'])
    first=start+skip
    assert first==0,(first,start,skip)
    result=dict(audio_packets=len(audio),aac_sha256=sound_id(path),audio_start=first,priming=skip,
                audio_stop=end,last_packet_samples=int(audio[-1]['duration']))
    if stock is None:
        assert end==SAMPLES
        return result
    assert end==stock.samples,(end,stock.samples)
    video=[p for p in rows if p['stream_index']==index['video']]
    assert all(int(b['dts'])>int(a['dts']) for a,b in zip(video,video[1:]))
    video=sorted(video,key=lambda p:int(p['pts']))
    assert len(video)==stock.count
    wrong=[j for j,p in enumerate(video) if int(p['pts'])!=j*VIDEO_TICK or int(p.get('duration',0))!=VIDEO_TICK]
    assert not wrong,f'Unexpected presentation timestamp at {wrong[:10]}'
    keys=[j for j,p in enumerate(video) if 'K' in p['flags']]
    missing=set(stock.keyframing)-set(keys)
    assert not missing,sorted(missing)
    result.update(video_packets=len(video),presentation_step=VIDEO_TICK,scale=VIDEO_SCALE,
                  first_pts=video[0]['pts'],last_pts=video[-1]['pts'],random_access=keys)
    if stock.complete:
        original=sound_id(ENCODED_SCORE)
        assert result['aac_sha256']==original,(result['aac_sha256'],original)
        result['aac_payload_unchanged']=True
    return result

def h264(path):
    # A key picture and its headers read as raw Annex B carry no MP4 colour data.
    stream=run(['ffmpeg',*LOG,'-nostdin','-threads','1','-i',str(path),'-map','0:v:0',
                '-c','copy','-frames:v','1','-bsf:v','h264_mp4toannexb','-f','h264','pipe:1'])
    assert stream.startswith((b'\x00\x00\x01',b'\x00\x00\x00\x01'))
    response=ffprobe('pipe:0','-show_streams',source=stream)
    v=response['streams'][0]
    return {k:v.get(k) for k in ('profile','level','width','height','pix_fmt','field_order',*CICP)}

def audio_props(a):
    assert a['codec_type']=='audio' and a['codec_name']=='aac'
    assert int(a['sample_rate'])==SR and int(a['channels'])==2 and a['channel_layout']=='stereo'
    assert int(a['start_pts'])==0 and Fraction(a['time_base'])==Fraction(1,SR)
    return {k:a[k] for k in ('codec_name','profile','channels','channel_layout','sample_rate','time_base','start_pts','duration_ts','bit_rate')}
def source_score():
    a=ffprobe(ENCODED_SCORE,'-show_streams')['streams'][0]
    info=audio_props(a)
    report=clock(ENCODED_SCORE,dict(audio=a['index']))
    assert int(a['duration_ts'])==SAMPLES
    print(info,report,flush=True)
    return dict(stream=info,packets=report)
def picture_props(v,stock):
    checks=dict(codec_name='h264',profile='High',level=42,width=stock.w,height=stock.h,
                pix_fmt='yuv420p',field_order='progressive',sample_aspect_ratio='1:1',**CICP)
    for k,value in checks.items():
        assert v.get(k)==value,(k,v.get(k),value)
    assert Fraction(v['r_frame_rate'])==Fraction(v['avg_frame_rate'])==FPS
    assert Fraction(v['time_base'])==Fraction(1,VIDEO_SCALE)
    assert int(v['start_pts'])==0
    assert int(v['duration_ts'])*Fraction(v['time_base'])==stock.length
    assert int(v['nb_frames'])==stock.count
    return {k:v[k] for k in (*checks,'r_frame_rate','avg_frame_rate','nb_frames','time_base','start_pts','duration_ts','bit_rate')}
def soundtrack_props(a,stock):
    output=audio_props(a)
    assert int(a['duration_ts'])==stock.samples,(a['duration_ts'],stock.samples)
    if stock.complete:assert 200000<=int(a['bit_rate'])<=285000,int(a['bit_rate'])
    return output

def certify_file(stock,path=None):
    path=path or stock.output
    assert Path(path).exists()
    info=ffprobe(path,'-show_streams','-show_format')
    assert len(info['streams'])==2
    streams={s['codec_type']:s for s in info['streams']}
    index={k:s['index'] for k,s in streams.items()}
    container=info['format']
    video=picture_props(streams['video'],stock)
    audio=soundtrack_props(streams['audio'],stock)
    assert abs(float(container['duration'])-float(stock.length))<.00001
    assert float(container['start_time'])==0.
    tags=container.get('tags',{})
    assert tags.get('title')==title()
    assert tags.get('comment','').replace('\r\n','\n')==comment()
    layout=mp4(path)
    assert len(layout['video'])==1
    desc=layout['video'][0]
    assert desc['avcc']==[1,100,42] and desc['entry']=='avc1',desc
    assert desc['cicp']==['nclx',1,1,1,0],desc
    assert desc['width']==stock.w and desc['height']==stock.h
    independent=h264(path)
    for key in independent:
        assert independent[key]==video[key],(key,independent[key],video[key])
    playout=clock(path,index,stock)
    size=Path(path).stat().st_size
    data=dict(id=stock.name,verified_utc=now(),video=video,audio=audio,
              container=layout,annex_b=independent,clock=playout,title=tags['title'],
              public_text_verified=True,bytes=size,sha256=digest(path))
    exportjson('test/'+stock.name+'-transport.json',data)
    print(stock.name,stock.count,'pictures,',stock.samples,'timed samples,',len(playout['random_access']),'access points.',
          f'{size/2**20:.2f} MiB',data['sha256'],flush=True)
    return data

def synthetic():
    # Structural test only. This byte string contains no video or codec data.
    def atom(key,bytes_):
        return struct.pack('>I4s',8+len(bytes_),key)+bytes_
    description=b'\0'*24+struct.pack('>HH',W,H)+b'\0'*50
    primaries=struct.pack('>4sHHHB',b'nclx',1,1,1,0)
    payload=atom(b'avc1',description+atom(b'colr',primaries)+atom(b'pasp',struct.pack('>II',1,1)))
    data=atom(b'stsd',struct.pack('>II',0,1)+payload)
    for atom_name in (b'stbl',b'minf',b'mdia',b'trak'):
        data=atom(atom_name,data)
    result=list(tables(data))
    assert result==[dict(entry='avc1',width=W,height=H,cicp=['nclx',1,1,1,0],sar=[1,1])],result
    print('Sample entry parser checked with synthetic metadata.')
    report=source_score()
    exportjson('test/source-access.json',report)

if __name__=='__main__':
    if len(sys.argv)==1:synthetic()
    else:certify_file(BY_NAME[sys.argv[1]])
