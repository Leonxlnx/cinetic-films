"""Local native staging and assembly. Every checkpoint is independently verifiable."""
from inputs import *
import subprocess as sp
from time import perf_counter as clock
from guard import report
HASH='sha256'
def jsonread(path):return json.loads(path.read_text('utf8'))
def save(path,data):
    temp=path.with_suffix('.partial.json')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
    temp.replace(path)
def receipts(files):
    return {os.path.relpath(f,ROOT).replace('\\','/'):digest(f) for f in sorted(set(files))}
def identity(files):
    return hashlib.sha256(json.dumps(files,sort_keys=True).encode()).hexdigest()
def probe(path,count,sound=False):
    data=json.loads(sp.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(path)]))
    streams=data['streams']
    video=next(x for x in streams if x['codec_type']=='video')
    expect=dict(codec_name='h264',pix_fmt='yuv420p',width=1920,height=1080,avg_frame_rate='60/1',
              r_frame_rate='60/1',field_order='progressive',color_transfer='bt709',color_space='bt709',
              color_primaries='bt709',color_range='tv',sample_aspect_ratio='1:1',time_base='1/15360',start_pts=0,
              duration_ts=count*256,nb_frames=str(count))
    for k,v in expect.items():
        if video.get(k)!=v:raise ValueError((path,k,v,video.get(k)))
    packet=json.loads(sp.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','packet=pts,dts,duration','-of','json',str(path)]))['packets']
    assert [i['dts'] for i in packet]==list(range(packet[0]['dts'],packet[0]['dts']+256*count,256))
    assert sorted(i['pts']for i in packet)==list(range(0,256*count,256))
    assert all(i['duration']==256 for i in packet)
    if sound:
        a=next(x for x in streams if x['codec_type']=='audio')
        assert a['codec_name']=='aac' and a['channels']==2 and a['sample_rate']=='48000'
        assert a['start_pts']==0 and abs(a['duration_ts']-count*800)<=48,a
    assert len(streams)==1+sound
    with path.open('rb') as f:
        start=f.read(4096)
        assert b'moov'in start and start.index(b'moov')<start.find(b'mdat')%9999
    return dict(streams=streams,frames=count,packet_dts_advance=256,first_pts=0,faststart=True,
                bytes=path.stat().st_size,seconds=count/60.,sha256=digest(path))
def stage(stage,files,shutter,command,path,begin,end,crf=15.45):
    expected=identity(files)
    receipt=path.with_suffix('.json')
    if path.exists() and receipt.exists():
        r=jsonread(receipt)
        if r['hash']==expected and r['movie']['sha256']==digest(path) and r['begin']==begin and r['end']==end and r['crf']==crf:
            print('verified reusable',path.name,flush=True)
            return
        raise ValueError(f'Input changed for {path.name}. Use a new revision.')
    temp=path.with_suffix('.partial.mp4')
    log=[]
    total=end-begin
    start=clock()
    stamps={}
    with sp.Popen(command(1920,1080,None,temp,total,crf),stdin=sp.PIPE,cwd=ROOT) as p:
        for i in range(begin,end):
            budget(ROOT)
            instant=clock()
            times=shutter(i)
            pixels=stage.expose(times)
            raw=pixels if isinstance(pixels,bytes) else pixels.tobytes()
            if len(raw)!=1920*1080*3:raise AssertionError(i)
            if min(i-begin,end-i-1)<3:stamps[str(i)]=hashlib.sha256(raw).hexdigest()
            p.stdin.write(raw)
            log.append((i,len(times),round(clock()-instant,5)))
            if (i-begin)%120==0:print(path.name,i,round((i-begin+1)/(clock()-start),1),'fps',report(ROOT),flush=True)
        p.stdin.close()
        if p.wait()!=0:raise ValueError('Encode')
    elapsed=clock()-start
    metadata=probe(temp,total)
    temp.replace(path)
    save(receipt,dict(begin=begin,end=end,crf=crf,movie=metadata,seconds=elapsed,hash=expected,inputs=files,boundaries=stamps,times=log))
    print(path,round(elapsed,2),'s',metadata['sha256'],flush=True)
def join(sources,files,score,cues,sound_files,dest):
    checked=[]
    seq=['ffconcat version 1.0']
    indices={}
    total=0
    for p in sources:
        r=jsonread(p.with_suffix('.json'))
        if identity(files)!=r['hash']or r['inputs']!=files:raise ValueError('Source mismatch '+str(p))
        if total!=r['begin']:raise ValueError('Gap '+str(p))
        n=r['end']-r['begin']
        movie=probe(p,n)
        if movie['sha256']!=r['movie']['sha256']:raise ValueError('Picture mismatch '+str(p))
        checked.append(dict(file=p.name,begin=total,end=total+n,sha256=movie['sha256']))
        seq.extend(["file '"+p.as_posix()+"'",f'duration {n/60:.12f}'])
        indices.update(r['boundaries'])
        total+=n
    edl=sources[0].parent/'shots.ffconcat'
    edl.write_text('\n'.join(seq)+'\n','utf8')
    temp=dest.with_suffix('.partial.mp4')
    sp.run(['ffmpeg','-hide_banner','-v','error','-threads','1','-nostdin','-y','-f','concat','-safe','0','-i',str(edl),
            '-threads','1','-i',str(score),'-map','0:v:0','-map','1:a:0','-c:v','copy','-video_track_timescale','15360',
            '-c:a','aac','-ac','2','-ar','48000','-b:a','256k','-movflags','+faststart',str(temp)],check=True)
    metadata=probe(temp,total,True)
    versions={k:sp.check_output([k,'-version']).decode().splitlines()[0]for k in ['ffmpeg','ffprobe']}
    receipt=dict(movie=metadata,sources=files,score=sound_files,audio=digest(score),cues=digest(cues),
                 stages=checked,uncompressed=indices,versions=versions)
    temp.replace(dest)
    save(dest.with_suffix('.json'),receipt)
    print(dest,metadata['sha256'],flush=True)

