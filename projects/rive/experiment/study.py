"""Private score study. Run only through projects/queue_run.py rive."""
from answer import *
from build import FILTER,TAG,MOVE
import hashlib,shutil

# Exact closed-GOP edit. The short comparison starts on the pull-back.
START,ACTION,REJOIN,END=2295,2362,2491,2700
COUNT=END-START
APPROVED=D/'final.mp4'
VOICE=M/'master.m4a'
NOTICE=(D/'public.txt').read_text(encoding='utf-8').strip()
VOLD=EX/'A-original.mp4'
VNEW=EX/'B-listening.mp4'
VBOTH=EX/'AB-320.mp4'
VREPEAT=EX/'AB-native.mov'
NOW=EX/'receipts.json'
TMP=EX/'segments'

def frozen():
    entries=read(N/'manifest.json')['files']
    assert entries['final.mp4']['sha256'].startswith('c4a963ce9a96')
    assert all(sha(D/key)==m['sha256'] for key,m in entries.items())
    paths=[*sorted(D.glob('*.py')),*sorted(D.glob('*.md')),*sorted(D.glob('*.json')),
           *sorted(N.glob('*.json')),M/'feeds-A.npy',VOICE]
    return hashlib.sha256(''.join(sha(q) for q in paths).encode('ascii')).hexdigest()

def validate(path,n,width,height,sound=False):
    st=probe(path)['streams'];v=st[0]
    assert v['codec_name']=='h264' and int(v['nb_frames'])==n,(path.name,v)
    assert (int(v['width']),int(v['height']))==(width,height)
    assert v['avg_frame_rate']=='60/1' and v['r_frame_rate']=='60/1'
    assert int(v['start_pts'])==0 and int(v['duration_ts'])==n*1000
    assert v['pix_fmt']=='yuv420p' and v['color_space']=='bt709' and v['color_range']=='tv'
    if sound:
        a=st[1]
        assert a['codec_name']=='aac' and int(a['sample_rate'])==48000
        assert int(a['start_pts'])==0 and int(a['duration_ts'])==n*800,(path.name,a)
    return dict(name=path.name,bytes=path.stat().st_size,sha256=sha(path),n=n,fps=60,w=width,h=height)

def section(name,begin,end):
    path=TMP/(name+'.mp4')
    ff(['-ss',f'{begin/60:.6f}','-i',APPROVED,'-map','0:v:0','-an','-c:v','copy',
        '-frames:v',str(end-begin),*TAG,*MOVE,path])
    validate(path,end-begin,1920,1080)
    return path

class Trial(film.Renderer):
    def still(self,f):
        self.canvas.save()
        draw(self.canvas,f,'tight')
        self.canvas.restore()
        return self.rgba

def exposure(frame,mode='native'):
    if 2364<=frame<2489:return 5,.24
    return basegate(frame,mode)
basegate=film.gate

def responsive_segment():
    path=TMP/'letter.mp4'
    # Same native picture pipeline and compression limits as the approved film.
    params=('colorprim=bt709:transfer=bt709:colormatrix=bt709:'
        'aq-mode=2:aq-strength=0.82:ref=3:bframes=3:rc-lookahead=20:'
        'lookahead-threads=1:sliced-threads=0:open-gop=0')
    cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-nostdin',
        '-threads','1','-filter_threads','1','-f','rawvideo','-pix_fmt','rgba',
        '-s:v','1920x1080','-framerate','60','-i','pipe:0',
        '-map','0:v:0','-an','-vf',FILTER,'-fps_mode','passthrough',
        '-c:v','libx264','-preset','medium','-profile:v','high','-level:v','4.2',
        '-crf','14.4','-threads','2','-g','120','-keyint_min','1',
        '-maxrate','22M','-bufsize','24M','-x264-params',params,
        '-pix_fmt','yuv420p','-chroma_sample_location','left',*TAG,*MOVE,str(path)]
    art=Trial()
    film.gate=exposure
    try:
        with subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,
              creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0)) as enc:
            for frame in range(ACTION,REJOIN):
                if (frame-ACTION)%32==0:
                    guard.budget(EX,10)
                    print('Native test',frame,now(),flush=True)
                rgba=art.exposed(frame)
                assert enc.stdin.write(memoryview(rgba).cast('B'))==rgba.nbytes
            enc.stdin.close()
            assert enc.wait()==0
    finally:
        film.gate=basegate
    validate(path,REJOIN-ACTION,1920,1080)
    return path

def assemble(before,act,after):
    path=TMP/'new-picture.mp4'
    group=TMP/'order.ffconcat'
    group.write_text('ffconcat version 1.0\n'+''.join(
        "file '"+p.name+"'\n"+f'duration {n/60:.9f}\n'
        for p,n in [(before,ACTION-START),(act,REJOIN-ACTION),(after,END-REJOIN)]),encoding='ascii')
    ff(['-f','concat','-safe','1','-i',group,'-an','-map','0:v','-c:v','copy',*TAG,*MOVE,path])
    validate(path,COUNT,1920,1080)
    return path

def meta(title):
    return ['-metadata','title=Rive private comparison | '+title,'-metadata','comment='+NOTICE]
def music(video,path):
    # Keep a short AAC lead and copy each packet directly into both MP4s.
    ff(['-i',video,'-ss','38.15','-itsoffset','-0.10','-i',VOICE,
        '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','copy',*meta(path.stem),*TAG,*MOVE,path])
    return validate(path,COUNT,1920,1080,True)

def compare(left,right,path):
    scale='scale=320:180:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp'
    ff(['-filter_complex_threads','1','-i',left,'-threads','1','-i',right,
        '-filter_complex',f'[0:v]{scale}[a];[1:v]{scale}[b];[a][b]hstack=inputs=2,setsar=1,format=yuv420p[v]',
        '-map','[v]','-map','1:a:0','-c:a','copy','-c:v','libx264','-preset','fast',
        '-profile:v','high','-crf','11','-threads','2','-g','120','-keyint_min','1',
        '-chroma_sample_location','left','-fps_mode','passthrough',*meta('Left original, right responsive'),
        *TAG,*MOVE,path])
    return validate(path,COUNT,640,180,True)

def continuous(video_a,video_b):
    # The AAC decoder's noise state depends on all preceding packets. For
    # sample-exact replay also include an A then B reel in floating-point PCM.
    group=TMP/'repeat.ffconcat'
    group.write_text('ffconcat version 1.0\n'+''.join(
        "file '"+p.name+"'\n"+f'duration {COUNT/60:.9f}\n'
        for p in (video_a,video_b)),encoding='ascii')
    ff(['-f','concat','-safe','1','-i',group,'-threads','1','-i',APPROVED,
        '-map','0:v:0','-map','1:a:0','-c:v','copy',
        '-af',f'atrim=start_sample={START*800}:end_sample={END*800},asetpts=N/SR/TB,aloop=loop=1:size={COUNT*800}:start=0',
        '-c:a','pcm_f32le',*meta('Approved then listening'),*TAG,*MOVE,VREPEAT])
    receipt=validate(VREPEAT,2*COUNT,1920,1080)
    tr=probe(VREPEAT)['streams'][1]
    assert tr['codec_name']=='pcm_f32le' and int(tr['duration_ts'])==2*COUNT*800
    return receipt

def packet_map(path):
    info=subprocess.check_output(['ffprobe','-v','error','-select_streams','a','-show_packets',
        '-show_entries','packet=pts,data_hash','-show_data_hash','SHA256','-of','json',path])
    return {pkt['pts']:pkt['data_hash'] for pkt in json.loads(info)['packets']}

def wav(path,master=False):
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-threads','1','-i',str(path),
         '-map','0:a:0','-vn','-threads','1','-filter_threads','1','-af']
    start=START*800 if master else 0
    samples=COUNT*800*(2 if path==VREPEAT else 1)
    cmd.extend([f'atrim=start_sample={start}:end_sample={start+samples}','-c:a','pcm_f32le','-f','f32le','pipe:1'])
    return subprocess.check_output(cmd)
def visual(path,master=False):
    cmd=['ffmpeg','-nostdin','-hide_banner','-loglevel','error','-xerror','-threads','1']
    if master:cmd+=['-ss','38.25']
    cmd+=['-i',str(path),'-map','0:v:0','-an','-threads','1','-filter_threads','1','-f','framemd5','pipe:1']
    rows=subprocess.check_output(cmd).decode('ascii').strip().splitlines()
    result=[row.split(',')[-1].strip() for row in rows if not row.startswith('#')]
    assert len(result)==COUNT,(path,len(result))
    return result

def verify():
    original=visual(APPROVED,True)
    base=visual(VOLD)
    new=visual(VNEW)
    assert original==base
    assert original[:ACTION-START]==new[:ACTION-START] and original[REJOIN-START:]==new[REJOIN-START:]
    changes=[START+i for i,(l,r) in enumerate(zip(base,new)) if l!=r]
    assert changes and min(changes)>=ACTION and max(changes)<REJOIN
    score=wav(APPROVED,True)
    expected=COUNT*800*8
    assert len(score)==expected,(len(score),expected)
    audio=[]
    packets=packet_map(APPROVED)
    excerpt=packet_map(VOLD)
    assert all(packets[pts+START*800]==h for pts,h in excerpt.items())
    base_pcm=wav(VOLD)
    for p in (VOLD,VNEW,VBOTH):
        a=wav(p)
        assert len(a)==expected,(p.name,len(a),expected)
        assert packet_map(p)==excerpt and a==base_pcm
        audio.append(dict(name=p.name,identical_aac_packets=len(excerpt),
                         sha256=hashlib.sha256(a).hexdigest()))
    assert wav(VREPEAT)==score*2
    return dict(changed_closed_gops=[ACTION,REJOIN],outside_identical=len(original)-len(changes),
        identical_master_reference=COUNT,first_changed=min(changes),last_changed=max(changes),
        samples=COUNT*800,decoded_audio_sha256=hashlib.sha256(score).hexdigest(),tests=audio)
def run():
    TMP.mkdir(exist_ok=True)
    master=frozen()
    start=now()
    ref=section('old-picture',START,END)
    head=section('head',START,ACTION)
    tail=section('tail',REJOIN,END)
    records=[music(ref,VOLD)]
    print('Reference',records,flush=True)
    changed=responsive_segment()
    candidate=assemble(head,changed,tail)
    records.append(music(candidate,VNEW))
    records.append(compare(VOLD,VNEW,VBOTH))
    records.append(continuous(ref,candidate))
    print('Checking decoded frames and soundtrack',flush=True)
    audit=verify()
    from judge import review
    audit.update(review(VBOTH,VNEW,START,END))
    assert frozen()==master
    save(NOW,dict(start=start,end=now(),source_sha256=sha(APPROVED),frozen_digest=master,
        active=[2364,2489],range=[START,END],files=records,checks=audit))
    print('Verified',NOW,flush=True)
if __name__=='__main__':run()
