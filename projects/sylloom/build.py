"""Queue-only export. The first call loads typography and music analysis.
All three outputs are direct 60 Hz photographs of the stage in camera.py.
"""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
import argparse, datetime, json, os, subprocess, time, hashlib
from dataclasses import dataclass
from timing import FPS, R, SPF, FRAMES

@dataclass(frozen=True)
class Cut:
    name:str
    start:int
    stop:int
    width:int
    quality:float
    speed:str
    @property
    def frames(self):return self.stop-self.start
    @property
    def height(self):return self.width*9//16
    @property
    def seconds(self):return self.frames/FPS
    @property
    def target(self):return P/(self.name+'.mp4')
    @property
    def partial(self):return P/'cache'/(self.name+'.work.mp4')

CUTS={
    'challenge':Cut('challenge',1632,2028,1280,16,'veryfast'),
    'preview':Cut('preview',0,FRAMES,960,17,'veryfast'),
    'final':Cut('final',0,FRAMES,1920,14.7,'fast'),
}
def date():return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def emit(path,data):
    temp=path.with_suffix('.partial.json')
    temp.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf-8')
    temp.replace(path)
def checksum(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def note(cut,tag,**values):
    print(date(),cut.name,tag,*(f'{k}={v}'for k,v in values.items()),flush=True)
def source_summary():
    return {f.name:checksum(f) for f in [*sorted(P.glob('*.py')),P/'cache'/'program.wav',P/'cache'/'pressure.npz',P/'public.txt']}

def encoder(cut):
    # Input bytes are full-range B,G,R,A in the display's Rec.709 space.
    # Matrix conversion and range contraction happen exactly once.
    vf=('scale=iw:ih:flags=lanczos+accurate_rnd:in_range=full:out_color_matrix=bt709:out_range=tv,'
        'format=yuv420p,setsar=1,'
        'setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
    av=(f'atrim=start_sample={cut.start*SPF}:end_sample={cut.stop*SPF},'
        'asetpts=PTS-STARTPTS')
    params=('threads=3:lookahead-threads=1:sliced-threads=0:force-cfr=1:'
        'colorprim=bt709:transfer=bt709:colormatrix=bt709:'
        'keyint=120:min-keyint=15:scenecut=40:aq-mode=1:aq-strength=0.85')
    keys=[0,240,471,816,1048,1392,1738,1853,2199,2314,2429,2544,2602]
    sync=[(k-cut.start)/FPS for k in keys if cut.start<k<cut.stop]
    metadata=(P/'public.txt').read_text('utf-8-sig').strip()
    cmd=['ffmpeg','-hide_banner','-nostdin','-v','warning','-y',
        '-filter_threads','1','-filter_complex_threads','1',
        '-f','rawvideo','-pixel_format','bgra','-video_size',f'{cut.width}x{cut.height}',
        '-framerate',str(FPS),'-threads','1','-i','pipe:0',
        '-threads','1','-i',str(P/'cache'/'program.wav'),
        '-map','0:v:0','-map','1:a:0','-map_metadata','-1','-map_chapters','-1',
        '-vf',vf,'-af',av,
        '-c:v','libx264','-preset',cut.speed,'-crf',str(cut.quality),
        '-profile:v','high','-level:v','4.2','-pix_fmt','yuv420p',
        '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv',
        '-x264-params',params,'-threads:v','3','-r:v',str(FPS),'-fps_mode:v','cfr',
        '-video_track_timescale','60000',
        '-c:a','aac','-profile:a','aac_low','-b:a','256k','-ar',str(R),'-ac','2','-threads:a','1',
        '-metadata','title=Sylloom · Read the beat','-metadata','comment='+metadata,
        '-metadata','description=Sylloom sets your words in motion to the beat of your music. '
                    'Cue one word on the kick and the next on the clap.',
        '-metadata:s:v:0','handler_name=Sylloom','-metadata:s:a:0','handler_name=Designed by KV',
        '-use_editlist','1','-movflags','+faststart+write_colr']
    if cut.name.endswith('-silk'):cmd.extend(['-movie_timescale','60000'])
    if sync:cmd.extend(['-force_key_frames',','.join(f'{v:.8f}'for v in sync)])
    cmd.append(str(cut.partial))
    return cmd

def probe(path,count=False):
    cmd=['ffprobe','-v','error','-threads','1']
    if count:cmd+=['-count_frames']
    cmd+=['-show_format','-show_streams','-of','json',str(path)]
    return json.loads(subprocess.check_output(cmd))
def validate(cut,path):
    stats=probe(path)
    st=stats['streams']
    assert len(st)==2
    v,a=st
    for s in (v,a):
        assert float(s['start_time'])==0 and abs(float(s['duration'])-cut.seconds)<.00001
    assert (int(v['width']),int(v['height']))==(cut.width,cut.height)
    assert v['codec_name']=='h264'and v['profile']=='High'and v['field_order']=='progressive'
    assert int(v['nb_frames'])==cut.frames and v['avg_frame_rate']=='60/1'
    assert v['pix_fmt']=='yuv420p'and v['sample_aspect_ratio']=='1:1'
    assert [v[k]for k in ('color_space','color_transfer','color_primaries','color_range')]==['bt709','bt709','bt709','tv']
    assert (a['codec_name'],a['profile'],int(a['sample_rate']),a['channels'])==('aac','LC',R,2)
    assert 'Designed by KV' in stats['format']['tags']['comment']
    return stats

def render(cut):
    guard.budget(P,10)
    from camera import Photo
    edition=json.loads((P/'cache'/'release-edit.json').read_text('utf-8'))
    assert edition['edition']=='F2','Regenerate the selected music edit.'
    camera=Photo(cut.width,cut.name)
    log=P/'cache'/(cut.name+'.encoder.log')
    record=dict(name=cut.name,start=date(),first_frame=cut.start,
                stop_frame=cut.stop,size=[cut.width,cut.height],files=source_summary())
    begin=time.monotonic()
    note(cut,'opening',range=(cut.start,cut.stop),size=(cut.width,cut.height))
    with log.open('wb')as err:
        pipe=subprocess.Popen(encoder(cut),stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=err,
            creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for index in range(cut.start,cut.stop):
                if (index-cut.start)%120==0:
                    guard.budget(P,10)
                    note(cut,'frame',index=index,seconds=round(time.monotonic()-begin,2))
                a=camera.shoot(index)
                assert a.shape==(cut.height,cut.width,4) and a.flags.c_contiguous
                view=memoryview(a).cast('B')
                n=pipe.stdin.write(view)
                if n!=view.nbytes:raise OSError('incomplete raw-frame write')
            pipe.stdin.close()
            ret=pipe.wait()
            if ret:raise RuntimeError('ffmpeg exit '+str(ret))
        except BaseException:
            if pipe.poll() is None:pipe.kill()
            pipe.wait()
            err.flush()
            print(log.read_text('utf-8',errors='replace')[-1200:],file=sys.stderr)
            raise
    if cut.stop>=2429:
        assert camera.decoded_replays==115 and not camera.memo
        emit(P/'cache'/(cut.name+'.loop.json'),camera.digests)
    validate(cut,cut.partial)
    # A single AVC stream and one audio edit. No segment joins.
    cut.partial.replace(cut.target)
    seconds=time.monotonic()-begin
    record.update(finish=date(),run_seconds=round(seconds,2),fps=round(cut.frames/seconds,2),
        bytes=cut.target.stat().st_size,sha256=checksum(cut.target),identical_phases=camera.decoded_replays)
    emit(P/'cache'/(cut.name+'.job.json'),record)
    note(cut,'complete',bytes=record['bytes'],seconds=record['run_seconds'],sha=record['sha256'])
    return record

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('cut',choices=list(CUTS))
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--inspect',action='store_true',help='Check the type and timings first')
    parser.add_argument('--refresh',action='store_true',help='Refresh the scored preview before the final')
    ns=parser.parse_args()
    cut=CUTS[ns.cut]
    if ns.inspect:
        from edges import boundaries,poses,mechanics
        boundaries()
        poses()
        mechanics()
    if ns.refresh:
        assert cut.name=='final','Use --refresh with final only.'
        from delivery import verify
        preview=CUTS['preview']
        render(preview)
        verify(preview)
    render(cut)
    if ns.check:
        from delivery import verify
        verify(cut)
