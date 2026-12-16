"""Private local reference study. Never included in the edit."""
import sys,wave
from pathlib import Path
proj=Path(__file__).resolve().parents[1]
workspace=proj.parents[1]
library=workspace/'work/nine'
sys.path[:0]=[str(workspace/'projects'),str(library)]
import guard
guard.gentle()
import detail
import numpy as np
from PIL import Image
for i,overview,twos,native,audios in [
 ('3',[(0,2040,75)],[(72,172,8),(1040,1232,12)],[(113,130,1),(1072,1085,1)],[(.5,5.9),(34.6,41.5)]),
 ('6',[(0,541,20)],[(67,139,5),(291,395,8)],[(125,141,1),(348,362,1)],[(2.0,5.3),(9.5,14.4)]),
 ('7',[(0,897,32)],[(0,171,10),(542,719,18)],[(59,89,1)],[(0.,3.2),(8.667,15.)])]:
 guard.budget(proj,10)
 for name,windows in [('story',overview),('motion',twos),('detail',native)]:
  detail.sheet(i,windows,width=218,cols=6,target=proj/'proof'/f'ref-{i}-{name}.jpg')
 src=np.load(library/i/'mono.npy')
 sound=np.concatenate([np.concatenate((src[round(a*24000):round(b*24000)],np.zeros(5200))) for a,b in audios])
 with wave.open(str(proj/'proof'/f'ref-{i}.wav'),'wb') as out:
  out.setparams((1,2,24000,0,'NONE','not compressed'))
  out.writeframes(np.int16(np.clip(sound,-1,1)*31700).tobytes())
 detail.inspect(i,native)
print('Read six private intervals at native cadence.')
