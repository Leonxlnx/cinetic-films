"""Short AAC listening and transient checks during design. No video output."""
import mix
from score import *
from collections import Counter
import render

def impression():
 guard.budget(R,10)
 music,sfx,hits=mix.bus()
 z=music+sfx
 assert np.isfinite(z).all()
 z*=gain(mix.TARGET-loud(z))
 z=mix.control(z)
 print('PCM',round(loud(z),2),'LUFS',round(mix.dbtp(z),2),'dBTP',
       'corr',round(float(np.corrcoef(z.T)[0,1]),3),'mono',round(loud(mono(z)),2))
 status=[]
 for cue in hits:
  t=cue.frame*SPF
  dry=cue.signal[:sec(.37)]
  before=min(t,sec(.079))
  window=z[t-before:t+len(dry)+sec(.079)]
  k,cc,evidence,sep=mix.match(window,dry)
  delay=round(1000*(k-before)/F,3)
  onset='score' if cue.music else round(np.argmax(np.abs(mono(dry[:sec(.06)])))*1000/F,2)
  status.append(dict(frame=cue.frame,cc=round(float(cc),5),delay=delay,evidence=evidence,music=cue.music,peak_60ms=onset))
 print([(a['frame'],round(a['cc'],2),a['delay'],a['peak_60ms']) for a in status],flush=True)
 attacks=np.load(R/'data/onsets.npy')[:,0]
 for f,action in mix.SCORE_MARKS:
  when=f/60
  use=[off for start,off in music_ranges() if when>=start-.03][-1]
  pos=when+use
  nearest=attacks[np.abs(attacks-pos).argmin()]
  print('Source attack',f,'%.3f / %+.1f ms'%(nearest,1000*(nearest-pos)))
 (R/'data'/'sound-test.json').write_text(json.dumps(status,indent=2),'utf-8')
 for name,start,end in [('rumble',0,319),('graphite',320,676),('fall',2390,2700),('tower',1454,1831),('trigger',843,1106)]:
  wave=R/'review'/(name+'.wav')
  aac=wave.with_suffix('.m4a')
  write(wave,edges(z[start*SPF:end*SPF],.005 if start else 0,.013))
  render.ff(['-i',wave,'-vn','-sn','-map_metadata','-1','-c:a','aac','-b:a','256k','-ar','48000','-ac','2',
             '-movie_timescale','60000','-movflags','+faststart',aac])
  st=render.info(aac)['streams'][0]
  wanted=(end-start)*SPF
  d=decode(aac)
  print(name,'samples',wanted,st['duration_ts'],'decoded',len(d),'tp',round(mix.dbtp(d),2),'LUFS',round(loud(d),2))
  assert int(st['duration_ts'])==wanted
if __name__=='__main__':impression()


