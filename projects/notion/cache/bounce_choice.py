"""Small diagnostic of the returning pencil phrase relative to the full 82-cue mix."""
from pathlib import Path
import math,sys,subprocess as sp
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
from score import *
guard.budget(D)
class Dry(Mix):
    def sound(self,i,b,name,*args,**kw):
        if 62.9<=b<64.25:super().sound(i,b,name,*args,**kw)
m=Dry();m.arrange()
start=34.9;stop=37.95
start=samples(start);stop=samples(stop)
final,fs=sf.read(D/'out'/'mix.wav',start=start,stop=stop,dtype='float32',always_2d=True)
levels=json.loads((D/'out'/'levels.json').read_text('utf8'))
gain=float(db(-14.1-levels['original_loudness']))
base=m.effects[start:stop]*gain
def version(boost,shift,rate):
    alt=Mix()
    for c in m.cues:
        i=int(c['file'][3:-4]);b=c['beat'];name=c['action']
        level=c['target_rms_db']
        speed=c['rate']
        if 'Pencil returns' in name:level+=boost;speed*=rate
        elif 'Hang' in name:b+=shift
        elif 'Last push' in name:b-=shift*.7;level-=1.
        alt.sound(i,b,name,level,c['source_sync_s'],*c['source_trim_s'],speed,c['pan'],c['highpass_hz'],
                  c['lowpass_hz'],c['attack_s'],c['release_s'],c['reverse'])
    y=final-base+alt.effects[start:stop]*gain
    print('peak',boost,shift,rate,round(float(todb(np.max(np.abs(y)))),3),flush=True)
    return y
gap=np.zeros((samples(.26),2),'f4')
y=np.vstack((final,gap,version(3.4,.11,1.),gap,version(5.2,.15,.86),gap,base,gap))
sf.write(D/'cache'/'ab-score.wav',y,FS)

