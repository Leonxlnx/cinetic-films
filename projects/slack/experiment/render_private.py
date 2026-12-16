"""Build the isolated, scored 60 fps excerpt and its two-up comparison.

All outputs, receipts and transient files stay in this directory. The
approved project is read only. The 320 pixel columns use equivalent 960
pixel workprints before identical filtering. The AAC is a packet-exact
excerpt of the approved soundtrack, including its decoder pre-roll.
"""
from pathlib import Path
import sys
EX=Path(__file__).resolve().parent
BASE=EX.parent
sys.path[:0]=[str(BASE),str(BASE.parent)]
import guard
guard.gentle()
import json, csv, hashlib, subprocess, time
from dataclasses import replace
import numpy as np
import cv2
import skia as sk
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
import receiver
import stock
import build
from build import sha, read, save, command, confirm_video, characteristics, inspect_timing
from stock import active_stage, crc
from clearance import verify

FIRST,END=2048,2400
LENGTH=END-FIRST
SPAN=LENGTH/60.
SOUND=EX/'sound-study.m4a'
VIDEO=EX/'private-picture.mp4'
OUT=EX/'return.mp4'
PAIR=EX/'paired.mp4'
ORIGINAL=BASE/'preview.mp4'
MASTER=BASE/'final.mp4'
SOURCE=BASE/'cache'/'score.m4a'
TITLE='Slack huddles'
COMMENT=(BASE/'public.txt').read_text('utf-8').strip()
TOOLS=['ffmpeg',*build.BASE]
CUT=build.Cut('private',960,15.2,'veryfast',(FIRST,END),str(OUT))
BOTH=replace(CUT,name='pair',width=640,file=str(PAIR))
# An MP4 comparison is twice the width of one 320 x 180 image.
class Side:
    width=640
    height=180
    frames=LENGTH
    points=(FIRST,END)

def inputs():
    original={}
    for path in BASE.glob('*'):
        if path.is_file() and path.suffix in ('.py','.txt','.md','.json','.mp4','.jpg'):
            original[path.name]=sha(path)
    assert original['final.mp4']==read(BASE/'reports'/'master-receipt.json')['sha256']
    assert original['preview.mp4']==read(BASE/'reports'/'preview-receipt.json')['sha256']
    assert original['poster.jpg']==read(BASE/'reports'/'technical.json')['poster']['sha256']
    assert sha(SOURCE)==read(BASE/'cache'/'score-hearing.json')['stream_sha256']
    return dict(approved=original,study={p.name:sha(p) for p in EX.glob('*.py')},
                audio=sha(SOURCE))

def reference():
    data={}
    for p in (BASE/'cache'/'preview').glob('*.csv'):
        with p.open('r',encoding='utf-8') as stream:
            for r in csv.DictReader(stream):
                f=int(r['position'])
                if FIRST<=f<END:data[f]=r['source_crc32']
    assert sorted(data)==list(range(FIRST,END))
    return data

class Proof(stock.Stage):
    def draw(self,t):
        if t<receiver.FIRST or t>=receiver.LAST:
            return super().draw(t)
        c=self.pen
        c.clear(sk.ColorTRANSPARENT)
        with active_stage(c,self.rgba):receiver.draw(c,float(t))
        assert c.getSaveCount()==1,t
        assert cv2.extractChannel(self.rgba,3).min()==255,t
        self.count+=1
        return self.rgba

    def frame(self,f):
        samples=receiver.exposure(f)
        if samples==stock.exposure(f):return super().frame(f)
        total=0.
        for t,w in samples:
            x=self.draw(t)
            total+=w
            if total==w:np.copyto(self.work,x,casting='safe')
            else:cv2.accumulateWeighted(x,self.work,w/total)
        cv2.convertScaleAbs(self.work,dst=self.output)
        return self.output

def sound():
    start=FIRST/60.
    args=[*TOOLS,'-copyts','-itsoffset',f'{-start:.12f}','-ss',f'{start-1024./48000.:.12f}',
          '-i',str(SOURCE),'-map','0:a:0','-c:a','copy','-map_metadata','-1',
          '-avoid_negative_ts','disabled','-movie_timescale','60000','-use_editlist','1',
          '-t',f'{SPAN:.12f}','-y',str(SOUND)]
    subprocess.run(args,check=True)
    return audio_stamp(SOUND)

def packets(path):
    cmd=['ffprobe','-v','error','-select_streams','a','-show_packets','-show_data_hash','sha256',
         '-show_entries','packet=pts,duration,side_data,data_hash','-of','json',str(path)]
    return json.loads(subprocess.check_output(cmd))['packets']

def audio_stamp(path):
    data=packets(path)
    ref=[p for p in packets(MASTER) if FIRST*800-1024<=p['pts']<END*800]
    assert len(data)==len(ref)==276
    assert data[0]['pts']==-1024 and data[0]['side_data_list'][0]['skip_samples']==1024
    for p,q in zip(data,ref,strict=True):
        assert p['duration']==q['duration']
        assert p['pts']==q['pts']-FIRST*800
        assert p['data_hash']==q['data_hash']
    assert data[-1]['pts']+data[-1]['duration']==LENGTH*800
    return dict(access_units=len(data),offset=0,program_samples=LENGTH*800,identical_to_master=True)

def picture():
    start=time.perf_counter()
    scene=Proof(960,True)
    baseline=reference()
    affected=[]
    samples=0
    with (EX/'coverage.csv').open('w',newline='',encoding='utf-8') as f:
        rows=csv.writer(f)
        rows.writerow(('position','samples','approved_crc32','stroke_crc32','inside_edit'))
        p=subprocess.Popen(command(CUT,VIDEO),stdin=subprocess.PIPE,bufsize=8388608)
        try:
            for index in range(FIRST,END):
                if not (index-FIRST)%90:
                    guard.budget(BASE,10)
                    print(index,'after',round(time.perf_counter()-start,1),'seconds',flush=True)
                frame=scene.frame(index)
                passes=receiver.exposure(index)
                count=len(passes)
                samples+=count
                mark=crc(frame)
                live=any(receiver.FIRST<=t<receiver.LAST for t,w in passes)
                if baseline[index]!=mark:
                    assert live,(index,baseline[index],mark)
                    affected.append(index)
                rows.writerow((index,count,baseline[index],mark,live))
                view=memoryview(frame).cast('B')
                assert p.stdin.write(view)==len(view)
        finally:
            try:p.stdin.close()
            finally:code=p.wait()
        if code:raise subprocess.CalledProcessError(code,p.args)
    confirm_video(CUT,VIDEO,LENGTH)
    return dict(samples=samples,start=FIRST,end_exclusive=END,frames=LENGTH,seconds=SPAN,
        first_changed=min(affected),last_changed=max(affected),changed_count=len(affected),
        unchecked_outside=0,raster_seconds=round(time.perf_counter()-start,3))

def metadata(title,path):
    return ['-map_metadata','-1','-map_chapters','-1','-avoid_negative_ts','disabled',
        '-use_editlist','1','-movie_timescale','60000','-video_track_timescale','60000',
        '-movflags','+faststart+write_colr','-metadata','title='+TITLE+' / '+title,
        '-metadata','comment='+COMMENT,'-y',str(path)]

def score_cut():
    args=[*TOOLS,'-xerror','-i',str(VIDEO),'-i',str(SOUND),'-map','0:v:0','-map','1:a:0',
          '-c','copy',*metadata('Private ink study',OUT)]
    subprocess.run(args,check=True)

def paired():
    scale=('scale=320:180:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp:'
           'in_range=tv:out_range=tv:in_color_matrix=bt709:out_color_matrix=bt709,setsar=1')
    join=(f'[0:v]trim=start_pts={FIRST*1000}:end_pts={END*1000},setpts=PTS-STARTPTS,{scale}[a];'
          f'[1:v]setpts=PTS-STARTPTS,{scale}[b];[a][b]hstack=inputs=2:shortest=1,'
          'setparams=range=limited:color_primaries=bt709:color_trc=bt709:colorspace=bt709[v]')
    args=[*TOOLS,'-xerror','-copyts','-ss','33','-i',str(ORIGINAL),'-threads','1','-i',str(OUT),
        '-filter_complex_threads','1','-filter_complex',join,'-map','[v]','-map','1:a:0',
        '-c:a','copy','-pix_fmt','yuv420p','-fps_mode','passthrough',
        '-c:v','libx264','-preset','veryfast','-crf','12.4','-profile:v','high','-level:v','4.2',
        '-threads','2','-x264-params',build.X264,'-field_order','progressive',
        '-color_range','tv','-colorspace','bt709','-color_primaries','bt709',
        '-color_trc','bt709','-chroma_sample_location','left',
        '-bsf:v','h264_metadata=colour_primaries=1:transfer_characteristics=1:matrix_coefficients=1:video_full_range_flag=0',
        *metadata('Approved left / freehand stroke right',PAIR)]
    subprocess.run(args,check=True)

def checks(movie,cut):
    info=characteristics(movie)
    video=confirm_video(cut,movie,LENGTH)
    sound=next(s for s in info['streams'] if s['codec_type']=='audio')
    assert sound['channels']==2 and sound['start_pts']==0 and sound['time_base']=='1/48000'
    assert sound['duration_ts']==LENGTH*800
    assert info['format']['tags']['comment']==COMMENT
    assert abs(float(info['format']['duration'])-SPAN)<1e-5
    stamps=inspect_timing(movie,LENGTH,cut.points)
    subprocess.run([*TOOLS,'-xerror','-err_detect','explode','-threads','2','-i',str(movie),
        '-map','0:v:0','-map','0:a:0','-f','null','-'],check=True)
    return dict(file=movie.name,bytes=movie.stat().st_size,sha256=sha(movie),
        picture=[video['width'],video['height']],pts=stamps,aac=audio_stamp(movie),strict_decode=True)

def recover(now):
    previous=read(EX/'inputs.json')
    assert now['approved']==previous['approved'] and now['audio']==previous['audio']
    for name,value in previous['study'].items():
        if name!='render_private.py':assert now['study'][name]==value
    with (EX/'coverage.csv').open(newline='',encoding='utf-8') as f:
        entries=list(csv.DictReader(f))
    assert [int(r['position']) for r in entries]==list(range(FIRST,END))
    changed=[int(r['position']) for r in entries if r['approved_crc32']!=r['stroke_crc32']]
    assert all(receiver.FIRST<=f<receiver.LAST for f in changed)
    assert all(b==a+1 for a,b in zip(changed,changed[1:]))
    return dict(samples=sum(int(r['samples']) for r in entries),
        start=FIRST,end_exclusive=END,frames=LENGTH,seconds=SPAN,
        first_changed=min(changed),last_changed=max(changed),changed_count=len(changed),
        unchecked_outside=0,recovered_existing_excerpt=True)

def study():
    start=time.perf_counter()
    before=inputs()
    if '--pair-only' in sys.argv:
        frames=recover(before)
        save(EX/'comparison-inputs.json',before)
        clearance=read(EX/'clearance.json')
        audio=audio_stamp(SOUND)
    else:
        save(EX/'inputs.json',before)
        clearance=verify()
        audio=sound()
        frames=picture()
        score_cut()
    print('Applied',frames,flush=True)
    image=checks(OUT,CUT)
    print('Scored',image['bytes'],image['sha256'],flush=True)
    paired()
    twin=checks(PAIR,Side())
    print('Paired',twin['bytes'],twin['sha256'],flush=True)
    from examine import boards
    inspection=boards()
    assert before==inputs()
    report=dict(frames=frames,clearance=clearance,source_audio=audio,
        cut=image,pair=twin,inspection=inspection,approved_inputs_unchanged=True,
        elapsed_seconds=round(time.perf_counter()-start,3))
    save(EX/'proof.json',report)
    print('Complete',report['elapsed_seconds'],'seconds',flush=True)

if __name__=='__main__':study()
