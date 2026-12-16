"""Reproducible, lossless 60p reels and one colour-managed H.264 encode."""
from render import *
import re
from PIL import Image
CACHED=ROOT/'work'/'reels'
POSTER=2050
REELS=(
 ('open',0,298),
 ('lift',298,828),
 ('search',828,1262),
 ('translate',1262,1429),
 ('split',1429,1722),
 ('register',1722,1883),
 ('reveal',1883,2114),
 ('capture',2114,2406),
 ('entry',2406,2616),
 ('signature',2616,2700),
)
REEL={name:(a,b) for name,a,b in REELS}
TICKETS=(('open','lift'),('search','translate','split'),('register','reveal','capture','entry','signature'))
def expected(name):
    a,b=REEL[name]
    return CACHED/(ring(a,b)+'-'+name+'.mp4')
def settle(p,info):
    path=p.with_suffix('.json')
    path.write_text(json.dumps(info,indent=2,ensure_ascii=False),encoding='utf-8')
def inspect_file(p):
    cmd=['ffprobe','-v','error','-show_format','-show_streams','-of','json',str(p)]
    return json.loads(sp.check_output(cmd))
def validate_stream(p,frames,audio=False):
    meta=inspect_file(p)
    streams=meta['streams']
    assert len(streams)==1+audio,(len(streams),p)
    v=streams[0]
    assert v['codec_type']=='video' and v['codec_name']=='h264'
    assert v['width']==1920 and v['height']==1080
    assert v['r_frame_rate']==v['avg_frame_rate']=='60/1'
    assert v['sample_aspect_ratio']=='1:1'
    assert v['field_order']=='progressive'
    assert v['pix_fmt']=='yuv420p'
    assert v.get('color_range')=='tv'
    assert v['color_space']==v['color_primaries']==v['color_transfer']=='bt709'
    assert int(v['nb_frames'])==frames
    assert abs(float(v['duration'])*60-frames)<.001
    assert float(v['start_time'])==0.0
    if audio:
        au=streams[1]
        assert au['codec_type']=='audio' and au['codec_name']=='aac'
        assert au['channels']==2 and int(au['sample_rate'])==48000
        assert float(au['start_time'])==0.0
        assert abs(float(au['duration'])*60-frames)<.001
    return meta
def reel(name,force=False):
    p=expected(name)
    if p.exists() and p.with_suffix('.json').exists() and not force:
        meta=json.loads(p.with_suffix('.json').read_text('utf-8'))
        assert meta['native'] and sha(p)==meta['sha256']
        print('Reusing',p.name,'from',meta['start'],flush=True)
    else:
        a,b=REEL[name]
        export('film',a,b,p,1920,'master',native=True,validate=True)
    validate_stream(p,REEL[name][1]-REEL[name][0])
    return p
def reels(names,force=False):
    guard.budget(ROOT,10)
    CACHED.mkdir(exist_ok=True,parents=True)
    for name in names:
        if name not in REEL:raise ValueError(name)
    for name in names:
        reel(name,force)
        print(guard.report(ROOT),flush=True)
def concat():
    cache=CACHED/'master.ffconcat'
    lines=['ffconcat version 1.0']
    entries=[]
    previous=0
    for name,a,b in REELS:
        assert previous==a
        p=expected(name)
        data=json.loads(p.with_suffix('.json').read_text('utf-8'))
        assert data['native'] and data['width']==1920 and data['height']==1080
        assert data['fps']==60 and data['frame_in']==a and data['frame_out_exclusive']==b
        assert data['sha256']==sha(p),(name,'stale')
        validate_stream(p,b-a)
        lines.append('file '+p.name)
        entries.append(dict(reel=name,first=a,last=b-1,bytes=p.stat().st_size,sha256=data['sha256'],exposures=data['exposures']))
        previous=b
    assert previous==PLAY
    cache.write_text('\n'.join(lines)+'\n',encoding='ascii')
    return cache,entries
def encode(filename='final.mp4',crf=15.0,preset='medium',audio='cuts/mix-lock.wav'):
    guard.budget(ROOT,10)
    target=checked(filename)
    assert target.suffix=='.mp4'
    target.parent.mkdir(parents=True,exist_ok=True)
    aw=checked(audio)
    assert aw.exists()
    cache,manifest=concat()
    tmp=temporary(target)
    vf='settb=expr=1/60000,setpts=N*1000,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    command=['ffmpeg','-nostdin','-v','error','-xerror','-y']+FEATURES+[
      '-f','concat','-safe','1','-i',str(cache),'-i',str(aw),
      '-map','0:v:0','-map','1:a:0','-map_metadata','-1',
      '-vf',vf,'-fps_mode','cfr','-r','60',
      '-c:v','libx264','-preset',preset,'-crf',str(crf),'-profile:v','high','-level','4.2',
      '-bf','3','-g','120','-keyint_min','15','-pix_fmt','yuv420p',
      '-x264-params',SIGNAL+':aq-mode=3:aq-strength=0.82:ref=3:rc-lookahead=48'
    ]+COLOR+['-threads:v','2']+MP4A+['-threads:a','1']+FAST+[
      '-metadata','title=Name this jelly | Firefox',
      '-metadata','comment=Independent motion study. Garage Baker by 1000 Handz. 1000Handz.com. CC BY 4.0. Edited and mixed. https://creativecommons.org/licenses/by/4.0/',
      str(tmp)]
    stamp=now();tic=time.monotonic()
    sp.run(command,check=True)
    meta=validate_stream(tmp,PLAY,True)
    with tmp.open('rb') as fp:
        head=fp.read(1<<20)
        assert b'moov' in head and (b'mdat' not in head or head.index(b'moov')<head.index(b'mdat'))
    tmp.replace(target)
    result=dict(start=stamp,end=now(),wall_seconds=round(time.monotonic()-tic,2),reels=manifest,audio=str(aw.relative_to(ROOT)),audio_sha256=sha(aw),command=command,filename=str(target.relative_to(ROOT)),bytes=target.stat().st_size,sha256=sha(target),streams=meta['streams'])
    out=CACHED/(target.stem+'-encode.json')
    out.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
    print(f'{target.name} {target.stat().st_size/1048576:.2f} MiB in {result["wall_seconds"]}s. SHA-256 {result["sha256"]}',flush=True)
    return target
def poster(frame=POSTER,name='poster.jpg'):
    guard.budget(ROOT,10)
    import film
    pixels,n=exposure(film.act,frame,1920,1080,'master',validate=True)
    img=np.asarray(pixels)
    path=checked(name)
    Image.fromarray(cv2.cvtColor(img,cv2.COLOR_BGRA2RGB)).save(path,quality=98,subsampling=0)
    print(f'{path.name} f{frame} at {n} exposure(s), {path.stat().st_size} bytes, SHA-256 {sha(path)}',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='task',required=True)
    p=sub.add_parser('reel');p.add_argument('names',nargs='+',choices=REEL.keys());p.add_argument('--force',action='store_true')
    p=sub.add_parser('encode');p.add_argument('--output',default='final.mp4');p.add_argument('--crf',type=float,default=15.0);p.add_argument('--preset',default='medium');p.add_argument('--audio',default='cuts/mix-lock.wav')
    sub.add_parser('poster')
    a=parser.parse_args()
    if a.task=='reel':reels(a.names,a.force)
    if a.task=='encode':encode(a.output,a.crf,a.preset,a.audio)
    if a.task=='poster':poster()

