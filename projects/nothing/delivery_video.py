"""Gate-only delivery routines. Deterministic native sampling with bounded pipe memory."""
from common import *
import hashlib,json,subprocess,re,shutil,gc
from datetime import datetime,timezone
from dataclasses import dataclass
from fractions import Fraction

FFMPEG=shutil.which('ffmpeg')
FFPROBE=shutil.which('ffprobe')
assert FFMPEG and FFPROBE
F=[FFMPEG,'-nostdin','-hide_banner','-v','error','-xerror','-y','-threads','2','-filter_threads','1']
CONVERT=('scale=iw:ih:in_range=pc:out_range=tv:out_color_matrix=bt709:flags=accurate_rnd+full_chroma_int+full_chroma_inp,'
         'format=yuv420p,setsar=1,setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709')
COLOR=['-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv']
def read(args):
    p=subprocess.run([str(x) for x in args],capture_output=True,check=False)
    if p.returncode:raise RuntimeError(' '.join(str(x) for x in args)+'\n'+p.stderr.decode('utf8','replace')[-3200:])
    return p.stdout
def stream_info(file,packets=False):
    a=[FFPROBE,'-v','error','-threads','1','-of','json','-show_format','-show_streams','-show_data_hash','SHA256']
    if packets:a+=['-count_packets']
    a+=[str(file)]
    return json.loads(read(a))
def sha(file):
    with open(file,'rb') as f:
        return hashlib.file_digest(f,'sha256').hexdigest()
def recorded(file,start,end):
    info=stream_info(file,packets=True)
    s=next(x for x in info['streams'] if x['codec_type']=='video')
    assert int(s['nb_read_packets'])==end-start,(str(file),s)
    assert Fraction(s['avg_frame_rate'])==60 and Fraction(s['r_frame_rate'])==60,s
    assert int(s['start_pts'])==0 and abs(float(s['duration'])-(end-start)/60.)<.00005,s
    return s
def certify_design():
    # The original production retired its first product on this UTC date.
    # No time restriction applies to future rebuilds.
    start=datetime(2026,12,13,2,20,7,tzinfo=timezone.utc)
    elapsed=(datetime.now(timezone.utc)-start).total_seconds()
    if elapsed<10800.:
        raise RuntimeError('The original three-hour design period has not ended.')
def encode_pipe(path,width,height,crf,preset,threads,rate='24M',buf='30M'):
    args=F+['-f','rawvideo','-pixel_format','rgba','-video_size',f'{width}x{height}','-framerate','60',
        '-color_range','pc','-i','pipe:0','-an','-vf',CONVERT,
        '-c:v','libx264','-preset',preset,'-crf',str(crf),'-profile:v','high','-level:v','4.2',
        '-maxrate',rate,'-bufsize',buf,'-pix_fmt','yuv420p','-threads',str(threads),
        '-x264-params','keyint=120:min-keyint=16:open-gop=0:scenecut=40:aq-mode=3:aq-strength=0.82:rc-lookahead=25:colorprim=bt709:transfer=bt709:colormatrix=bt709',
        '-fps_mode','cfr','-video_track_timescale','60000',*COLOR,
        '-map_metadata','-1','-movflags','+write_colr','-metadata','title=Kiprill','-f','mp4',str(path)]
    return subprocess.Popen(args,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE,bufsize=0)

@dataclass
class Format:
    width:int
    quality:int
    crf:float
    preset:str
    threads:int
    samples:int=4
    def fingerprint(self):
        return json.dumps(self.__dict__,sort_keys=True)
CHALLENGE=Format(1120,2,17.4,'veryfast',2)
DRAFT=Format(1280,1,17.4,'veryfast',2)
NATIVE=Format(1920,2,16.3,'fast',3)
CHALLENGE_RANGE=(875,1430)

def source_hash(fmt):
    import inspect
    h=hashlib.sha256(fmt.fingerprint().encode('utf8'))
    # A muxing or measurement-only change can safely reuse picture samples.
    # Pixel, color conversion, input source or encoder changes invalidate them.
    for code in (inspect.getsource(encode_pipe),inspect.getsource(Output.chapter),CONVERT,repr(F),repr(COLOR)):
        h.update(code.encode('utf8'))
    modules='common shape typework workshop machine engrave bench bird views words opening binding tabletop delivery press_study stock_study seal exposure'.split()
    files=[D/(q+'.py') for q in modules]+list(D.glob('*.vert'))+list(D.glob('*.frag'))+list(D.glob('*.glsl'))+[A/'InstrumentSans.ttf']
    for path in sorted(files):
        h.update(path.name.encode('utf8'));h.update(path.read_bytes())
    return h.hexdigest()

class Output:
    def __init__(self,fmt,name):
        certify_design()
        self.spec=fmt
        self.name=name
        self.digest=source_hash(fmt)
        self.store=P/'cuts';self.store.mkdir(exist_ok=True)
        self.renderer=None
    def build(self):
        if self.renderer is not None:return
        from exposure import Exposure
        self.renderer=Exposure(self.spec.width,self.spec.quality,study=False,samples=self.spec.samples)
    def release(self):
        if self.renderer is not None:self.renderer.release();self.renderer=None;gc.collect()
    def chapter(self,start,end,reset=False):
        file=self.store/f'{self.name}-{start:04d}-{end:04d}.mp4'
        note=file.with_suffix('.json')
        if not reset and file.exists() and note.exists():
            got=json.loads(note.read_text())
            if got.get('source')==self.digest and got.get('sha256')==sha(file):
                recorded(file,start,end)
                print('Resuming at verified checkpoint',file.name,flush=True)
                return file
        self.build()
        r=self.renderer
        partial=file.with_name(file.stem+'.partial.mp4')
        stream=encode_pipe(partial,*r.sz,self.spec.crf,self.spec.preset,self.spec.threads)
        stamp=time.monotonic();last=stamp
        print('Render',file.name,'began',now(),flush=True)
        try:
            for index in range(start,end):
                packet=memoryview(r.capture(index))
                while len(packet):
                    wrote=stream.stdin.write(packet)
                    if not wrote:raise IOError('Encoder stopped while receiving a frame')
                    packet=packet[wrote:]
                if (index-start)%60==0:
                    guard.budget(D,10)
                    current=time.monotonic()
                    if current-last>24 or index==start:
                        fps=(index-start+1)/(current-stamp)
                        print('At frame',index,end,f'{fps:.2f} fps',guard.report(D),flush=True)
                        last=current
            stream.stdin.close()
            err=stream.stderr.read()
            code=stream.wait()
            if code:raise RuntimeError(err.decode('utf8','replace')[-2300:])
        except BaseException:
            if stream.poll() is None:stream.terminate()
            try:stream.wait(timeout=10)
            except Exception:stream.kill();stream.wait()
            detail=stream.stderr.read().decode('utf8','replace')
            if detail:print(detail[-1800:],flush=True)
            raise
        s=recorded(partial,start,end)
        partial.replace(file)
        seconds=time.monotonic()-stamp
        manifest=dict(start=start,end=end,seconds=seconds,source=self.digest,sha256=sha(file),extradata=s.get('extradata_hash'))
        note.write_text(json.dumps(manifest,indent=2))
        print('Checkpoint',file.name,file.stat().st_size,f'{seconds:.1f}s',flush=True)
        return file
def concat_input(parts):
    if len(parts)==1:return ['-i',str(parts[0])]
    hashes=[];codes=[]
    for p in parts:
        s=stream_info(p)['streams'][0]
        hashes.append(s.get('extradata_hash'))
        codes.append(tuple(s.get(k) for k in ['codec_name','codec_tag_string','profile','time_base','height','width','has_b_frames','color_space','color_transfer','color_primaries']))
    assert len(set(codes))==1 and len(set(hashes))==1 and hashes[0],(hashes,codes)
    ff=parts[0].parent/'join.ffconcat'
    ff.write_text('ffconcat version 1.0\n'+''.join(f"file '{p.name}'\n" for p in parts),encoding='ascii')
    return ['-f','concat','-safe','1','-i',str(ff)]
def header_options(parts):
    # Older FFmpeg/x264 combinations retain the scale matrix and omit the
    # other two color properties in the raw SPS. Check each original stream
    # before concat. A stream-copy header rewrite never reprocesses pixels.
    from verify import sps_values
    required={'video_full_range_flag':[0],'colour_primaries':[1],
              'transfer_characteristics':[1],'matrix_coefficients':[1]}
    observed=[sps_values(p) for p in parts]
    if all(all(s.get(k)==v for k,v in required.items()) for s in observed):
        return []
    print('Restoring missing H.264 VUI color fields during stream copy',observed,flush=True)
    return ['-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0']
def mux(parts,wav,dest,title,credit):
    partial=dest.with_name(dest.stem+'.muxing.mp4')
    args=F+concat_input(parts)+['-i',str(wav),'-map','0:v:0','-map','1:a:0','-map_metadata','-1','-c:v','copy',
        *header_options(parts),'-c:a','aac','-b:a','256k','-ac','2','-ar','48000','-threads','2',
        '-video_track_timescale','60000','-movie_timescale','60000',*COLOR,'-movflags','+faststart+write_colr',
        '-metadata','title='+title,'-metadata','comment='+credit,'-f','mp4',str(partial)]
    read(args)
    info=stream_info(partial,packets=True)
    v,a=info['streams'][:2]
    assert int(v['start_pts'])==0 and int(a['start_pts'])==0,(v,a)
    assert abs(float(v['duration'])-float(a['duration']))<.0002,(v['duration'],a['duration'])
    partial.replace(dest)
    print('Mux',dest.name,dest.stat().st_size,flush=True)
    return dest

def public_credit():
    return (D/'public.txt').read_text(encoding='utf8').strip()
def test_audio(start,end,alternative=False):
    import mix
    import soundfile as sf
    from scipy import signal
    from soundstage import produce,loud,limit,db,envelope
    palette=mix.score(start,end)
    if not alternative:
        audio,meta=produce(start,end,palette)
    else:
        with sf.SoundFile(M/'fmb21-CC.mp3') as src:
            src.seek(round(56.2*src.samplerate))
            x=src.read(round(((end-start)/60.+.1)*src.samplerate),always_2d=True,dtype='float32')
            x=signal.resample_poly(x,48000,src.samplerate,axis=0)[:(end-start)*800]
        x*=db(-16.55-loud(x))
        x+=palette.render(start,end)
        x*=db(-14.62-loud(x))
        audio,_,_=limit(x)
    envelope(audio,.034,.075)
    wav=P/('take-manta.wav' if alternative else 'take-baryon.wav')
    sf.write(wav,audio,48000,subtype='PCM_24')
    return wav
def challenge():
    certify_design()
    import postcard
    import verify
    import comparison
    postcard.export()
    comparison.print_contact()
    gc.collect()
    v=Output(CHALLENGE,'optics')
    a,b=CHALLENGE_RANGE
    try:
        movie=v.chapter(a,b)
        v.build()
        comparison.compare_frames(v.renderer)
        comparison.compositions(v.renderer)
    finally:v.release()
    for alt in (False,True):
        wav=test_audio(a,b,alt)
        dest=P/('alternate-manta.mp4' if alt else 'optical-preview.mp4')
        credit=('Manta Ray by MindsEye. Edited and mixed. https://freemusicarchive.org/music/MindsEye/single/manta-ray/ https://creativecommons.org/licenses/by/4.0/' if alt else public_credit())
        mux([movie],wav,dest,'Kiprill | Optical study',credit)
    verify.study(a,b)
    comparison.sounds()
    log('Built the first scored optical study with two music tests. Exported twelve individual local angle sources for the offline gallery.')
def complete(native=False,poster_frame=2286,force=False):
    certify_design()
    import mix
    import verify
    if not native:
        import optics_watch
        optics_watch.check()
        gc.collect()
    cfg=NATIVE if native else DRAFT
    stem='master' if native else 'draft'
    wav=mix.master_audio()
    gc.collect()
    v=Output(cfg,stem)
    try:parts=[v.chapter(a,b,reset=force) for a,b in [(0,900),(900,1800),(1800,2700)]]
    finally:v.release()
    out=D/('final.mp4' if native else 'preview.mp4')
    mux(parts,wav,out,'Kiprill | A Print That Moves',public_credit())
    verify.audit(out,native=native,poster=poster_frame)
    if native:
        import report
        report.delivery_record()
    log('Rendered and measured '+out.name+' at '+str(cfg.width)+' px width. See the separate verification record for media and cue checks.')

if __name__=='__main__':
    command=sys.argv[1]
    if command=='challenge':challenge()
    elif command=='draft':complete(False)
    elif command=='native':complete(True,int(sys.argv[2]) if len(sys.argv)>2 else 2286)
    elif command=='postcard':
        certify_design()
        import postcard
        postcard.export()
    else:raise ValueError(command)
