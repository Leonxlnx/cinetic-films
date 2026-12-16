"""Make one measured 1080p60 screening copy. Call through the serial render queue.
The input always remains on disk. A lower bitrate picture gets separate verification.
No uploads, no credential use. All measurements are from the encoded file.
"""
import argparse,hashlib,json,math,os,re,sys,subprocess as sp,tempfile
from pathlib import Path
import numpy as np
root=Path(__file__).resolve().parents[1]
work=root/'work'
sys.path.insert(0,str(root/'projects'))
import guard
guard.gentle()
os.chdir(root)

def digest(path):
    with open(path,'rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def probe(path):
    r=json.loads(sp.check_output(['ffprobe','-v','error','-show_entries','stream=codec_name,codec_type,width,height,avg_frame_rate,nb_frames,duration,pix_fmt,color_range,color_space,color_transfer,color_primaries,sample_rate,channels,start_time,bit_rate','-of','json',str(path)]))
    v,a=r['streams']
    assert v['width']==1920 and v['height']==1080 and v['avg_frame_rate']=='60/1'
    assert v['codec_name']=='h264' and v['pix_fmt']=='yuv420p' and v['color_space']==v['color_primaries']==v['color_transfer']=='bt709' and v['color_range']=='tv',v
    assert a['codec_name']=='aac' and a['sample_rate']=='48000' and a['channels']==2
    assert v['start_time']==a['start_time']=='0.000000' and abs(int(v['nb_frames'])/60-float(a['duration']))<=0.002
    return v,a
def packet_probe(path):
    audio=sp.check_output(['ffprobe','-v','error','-select_streams','a','-show_packets','-show_data_hash','SHA256','-show_entries','packet=pts,data_hash','-of','csv=p=0',str(path)])
    stamps=sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_packets','-show_entries','packet=pts_time','-of','csv=p=0',str(path)])
    ts=np.array(sorted(float(i) for i in stamps.splitlines() if i.strip()))
    assert len(ts)>=2400 and np.abs(np.arange(len(ts))/60-ts).max()<.000002
    return hashlib.sha256(audio).hexdigest(),len(ts)
def measure(movie,reference,stats):
    stats=stats.relative_to(root)
    filt=f'[0:v][1:v]libvmaf=n_threads=3:n_subsample=4:log_fmt=json:log_path={stats.as_posix()}'
    sp.run(['ffmpeg','-hide_banner','-nostdin','-v','error','-threads','2','-i',movie,'-threads','2','-i',reference,
            '-filter_complex_threads','2','-lavfi',filt,'-an','-f','null','-'],check=True)
    parsed=json.loads(stats.read_text('utf8'))
    series=[(r['frameNum'],float(r['metrics']['vmaf'])) for r in parsed['frames']]
    xs=np.array([v for t,v in series])
    assert len(series)==math.ceil(int(probe(movie)[0]['nb_frames'])/4),len(series)
    return dict(sample_interval=4,samples=len(series),mean=float(xs.mean()),p01=float(np.percentile(xs,1)),p05=float(np.percentile(xs,5)),minimum=float(xs.min()),check_frames=sorted(series,key=lambda r:r[1])[:9])
def new_stream(path,slug,megabytes):
    input_sha=digest(path)
    v,a=probe(path)
    tag=f'{slug}-{input_sha[:12]}-{megabytes}'
    folder=work/'mobile-renders'/tag
    folder.mkdir(exist_ok=True,parents=True)
    status=folder/'ready.json'
    out=folder/'screen.mp4'
    if status.exists():
        rec=json.loads(status.read_text('utf8'))
        assert rec['sha']==digest(out) and rec['source']==input_sha
        return rec
    assert not out.exists(),f'Inspect prior incomplete output {out}'
    assert 20<=megabytes<=100
    native=path.stat().st_size
    print(slug,input_sha,native,'budget',megabytes,flush=True)
    key_opts='keyint=120:min-keyint=24:aq-mode=3:aq-strength=0.85:rc-lookahead=45'
    seconds=int(v['nb_frames'])/60
    audio_rate=int(a.get('bit_rate') or 270000)
    rate=math.floor((megabytes*0.99*8e6/seconds-audio_rate)/1000)
    args=['ffmpeg','-nostdin','-hide_banner','-v','warning','-n','-threads','2','-filter_threads','1','-i',str(path),'-map','0:v:0','-map_metadata','-1','-map_chapters','-1','-c:v','libx264','-preset','slow','-threads:v','4','-x264-params',key_opts,'-b:v',f'{rate}k','-maxrate:v',f'{min(48000,rate*4)}k','-bufsize:v','62M','-pix_fmt','yuv420p','-profile:v','high','-level:v','4.2','-color_range','tv','-colorspace','bt709','-color_trc','bt709','-color_primaries','bt709','-fps_mode:v','passthrough']
    with tempfile.TemporaryDirectory(dir=folder) as temp:
        temp=Path(temp)
        passes=['-passlogfile',str(temp/'pass')]
        tmp=temp/'video.mp4'
        print('Pass 1 at',rate,'kbps',flush=True)
        guard.budget(folder)
        sp.run([*args,*passes,'-pass','1','-an','-f','null','-'],check=True)
        print('Pass 2',flush=True)
        sp.run([*args,*passes,'-pass','2','-map','0:a:0','-c:a','copy','-movflags','+faststart','-movie_timescale','48000',str(tmp)],check=True)
        print('Encode',tmp.stat().st_size,'bytes',flush=True)
        video,audio=probe(tmp)
        assert v['nb_frames']==video['nb_frames'] and a['nb_frames']==audio['nb_frames']
        assert packet_probe(path)==packet_probe(tmp),'Audio packets or picture timestamps changed'
        result=measure(tmp,path,folder/'quality.json')
        assert digest(path)==input_sha
        receipt=dict(file=out.relative_to(root).as_posix(),sha=digest(tmp),source=input_sha,slug=slug,bytes=tmp.stat().st_size,native_bytes=native,stats=result,video_kbps=rate)
        tmp.replace(out)
        status.write_text(json.dumps(receipt,indent=2)+'\n','utf8')
    return receipt
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("slug")
    parser.add_argument("megabytes",type=int)
    parser.add_argument("--file",type=Path)
    p=parser.parse_args()
    assert re.fullmatch('[a-z]+',p.slug)
    path=(p.file or root/'projects'/p.slug/'final.mp4').resolve(strict=True)
    assert path.is_relative_to(root) and path.suffix=='.mp4'
    print(json.dumps(new_stream(path,p.slug,p.megabytes),indent=2),flush=True)

