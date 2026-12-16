"""Follow the same source frames from Finder through the played timeline."""
from common import *
import film,takes,trim,cut_motion as cut,release
import wave

def check():
 duration=round(60*takes.DUR[3])
 first,last,_=trim.trim_info(trim.DONE)
 kept=[round(duration*t) for t in (first,last)]
 assert kept==[60,360]
 assert kept[1]-kept[0]==film.LENGTH[3]==300
 assert film.length(2)==film.STARTS[3]==75
 assert film.length(2)+film.length(3)==film.DURATION==375
 assert cut.PRESENT+film.DURATION==release.EDGE
 clips=[]
 for i in [2,3,0,1]:
  name=film.NAMES[i]
  offset=kept[0] if i==3 else 0
  original=[offset+film.MARK_IN[i],offset+film.MARK_OUT[i]]
  project=[film.STARTS[i],film.STARTS[i]+film.length(i)]
  assert 0<=original[0]<original[1]<=round(60*takes.DUR[i])
  assert project[1]==(75 if i==2 else 375)
  clips.append(dict(clip=name,original_source=original,project=project,full_screen=[cut.PRESENT+j for j in project]))
 # Validate all 375 output poses against the original per-clip motion functions.
 for f in range(film.DURATION):
  required=[2] if f<75 else [3]+[j for j in range(2) if f>=film.STARTS[j]]
  expected=[]
  for index in required:
   frame=film.at(index,f)+(kept[0] if index==3 else 0)
   expected.append(takes.subject(index,frame/60,grade=film.GAIN,alone=False))
  assert tuple(film.models(f))==tuple(expected),f
 assert cut.drive(cut.DROP-1).azure is False
 assert cut.drive(cut.DROP).azure is True
 a=cut.drive(cut.Q_IN-1)
 assert a.range_start==film.MARK_IN[0] and a.range_end==film.MARK_OUT[0]
 assert a.play==film.STARTS[0] and cut.drive(cut.CONNECT).stack==1
 b=cut.drive(cut.SECOND-1)
 assert b.play==film.STARTS[1] and b.drag[0]==1 and cut.drive(cut.SECOND).stack==3
 assert cut.drive(1575).gain==1. and cut.drive(1650).gain==film.GAIN
 assert cut.drive(1796).frame==0 and cut.drive(1796).push==1.
 # The viewer at release and the played result must describe the same frame.
 for f in [1650,1710,1730,1796]:
  scene=cut.drive(f)
  assert film.models(scene.frame,scene.stack,scene.gain)==film.models(scene.frame)
 with wave.open(str(private/'edit-reference.wav'),'rb') as wav:
  assert wav.getframerate()==48000 and wav.getnchannels()==2
  wav.setpos(cut.PRESENT*800)
  segment=wav.readframes(film.DURATION*800)
  assert len(segment)==film.DURATION*800*2*2
 return dict(basis='Model continuity at exact picture instants. Intervals include their first frame and exclude the last.',fps=60,
             quick_look_source_frames=duration,trimmed_range=kept,clips=clips,
             first_frame=cut.PRESENT,picture_count=film.DURATION,matched_source_poses=film.DURATION,
             waveform_source_samples=film.DURATION*800,waveform_pcm16_sha256=hashlib.sha256(segment).hexdigest(),
             saturation_ratio=film.GAIN,final_name_start=release.LOCKUP,settled=release.HOLD,quiet_pictures=2700-release.HOLD)
if __name__=='__main__':
 result=check()
 (proof/'edit-continuity.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(result))

