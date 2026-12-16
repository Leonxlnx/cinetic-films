"""Prove a two-GOP replacement route on the original camera-negative bytes.
Use this only in the queue, before an inserted section is exposed.
"""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import json,subprocess
begin=753;end=993
stage=ROOT/'experiment'/'packet-test';stage.mkdir(exist_ok=True)
original=ROOT/'earlier'/'final.mp4'
def capture(parts):
 return subprocess.check_output(list(map(str,parts)),creationflags=subprocess.CREATE_NO_WINDOW,cwd=stage)
def ff(parts):
 return capture(['ffmpeg','-hide_banner','-v','error','-y','-threads','1']+parts)
def view(path,stream='v'):
 q=['ffprobe','-v','error','-show_packets','-show_streams','-select_streams',stream+':0',
    '-show_entries','stream=duration,start_pts,time_base,extradata_hash:packet=pts,dts,duration,size,flags,data_hash',
    '-show_data_hash','SHA256','-of','json',path]
 a=json.loads(capture(q))
 s=a['streams'][0];p=a['packets']
 print(Path(path).name,stream,'duration',s['duration'],'start',s['start_pts'],'base',s['time_base'],
       'count',len(p),'headers',s['extradata_hash'][:22],'first',p[0]['pts'],p[0]['dts'],'last',p[-1]['pts'],p[-1]['dts'])
 return s,p
s,p=view(original)
ff(['-i',original,'-map','0:v:0','-an','-c:v','copy','-avoid_negative_ts','disabled',
    '-f','segment','-segment_format','mp4','-reset_timestamps','1','-segment_times','12.550000,16.550000',
    '-segment_format_options','video_track_timescale=60000:movie_timescale=60000:movflags=+write_colr','aaa-%d.mp4'])
layers=[view('aaa-%d.mp4'%k) for k in (0,1,2)]
(stage/'test.ffconcat').write_text("ffconcat version 1.0\nfile 'aaa-0.mp4'\nduration 12.550000\nfile 'aaa-1.mp4'\nduration 4.000000\nfile 'aaa-2.mp4'\nduration 28.450000\n")
ff(['-f','concat','-safe','0','-auto_convert','0','-i','test.ffconcat','-i',original,
    '-map','0:v:0','-map','1:a:0','-map_metadata','1','-c','copy','-avoid_negative_ts','disabled',
    '-movie_timescale','60000','-video_track_timescale','60000','-brand','mp42',
    '-movflags','+faststart+write_colr','repack.mp4'])
v2,p2=view('repack.mp4')
a,sound=view(original,'a')
a2,sound2=view('repack.mp4','a')
for first,next_ in [(p,p2),(sound,sound2)]:
 bad=[k for k,(x,y) in enumerate(zip(first,next_)) if x!=y]
 print('changed',len(bad),'first',bad[:4])
 if bad:print(first[bad[0]],next_[bad[0]])
assert p==p2 and sound==sound2
assert s['extradata_hash']==v2['extradata_hash']
print('Pure MP4 remux verification passed',flush=True)

