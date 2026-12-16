from pathlib import Path
import sys
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
import reels,matches,music
from score import *
from timing import PRESS,EXPORT,OPEN,CHOOSE

# A/B before the common limiter. Audition just the affected events in context.
def context(t):
  begin=t-.491;duration=1.114
  s=Score(duration)
  def bed(first,start,length,levels,*a,**kwargs):
      time=begin+np.arange(samples(duration))/FS
      x=bed_piece('origami.mp3',first+begin,duration)
      a,b=zip(*levels)
      x*=db(np.interp(time,a,b)).astype('f4')[:,None]
      add(s.music,x,0)
  s.music_at=bed
  music.band(s)
  track=[]
  for corrected in (False,True):
      s.effects.fill(.0);s.room.fill(.0)
      for q in cues:
          at=q['frame']/60.-begin
          if -.93<at<duration+.73:
              c=dict(q)
              if corrected and c['file'].startswith('mouse'):
                  c['source_sync_s']=music.PRESS_SOUND if 'click' in c['file'] else music.RELEASE_SOUND
              x,n=matches.reference(c)
              x*=float(db(c['gain_db']))
              add(s.effects,x,samples(at)-n)
              add(s.room,x[:,::-1],samples(at)-n,float(db(c['room_db'])))
      reverb=shape(s.room,7170,'lowpass')
      for lag,gain in ((.018,.73),(.051,.56),(.082,.42),(.136,.17)):
          add(s.effects,reverb,samples(lag),gain)
      track.extend([fade(s.effects+s.music,.013,.067),np.zeros((samples(.073),2),'f4')])
  return np.concatenate(track)
cues=reels.read(D/'prev/lineup-B-cues.json')
x=np.concatenate([context(t) for t in (PRESS,EXPORT,OPEN,CHOOSE)])
sf.write(D/'cache/pressure-context.wav',x*(.79/np.max(np.abs(x))),FS)

