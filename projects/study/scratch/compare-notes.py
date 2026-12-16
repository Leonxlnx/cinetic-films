"""Small proof rolls, same two accents in each take, bar phase only."""
from pathlib import Path
import sys,importlib.util
WORK=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
spec=importlib.util.spec_from_file_location('short',WORK/'scratch'/'short-bar.py')
short=importlib.util.module_from_spec(spec);spec.loader.exec_module(short)
from score import *
import tones
from contacts import DETAIL
PROOFS={
    'start':(.284,1.151),'first':(15.615,1.151),'second':(16.765,1.151),
    'diagonal':(28.501,1.151),'ink':(34.147,1.151),'close':(40.411,1.151)}
def roll(name):
    start,duration=PROOFS[name]
    layers={label:[] for label in ('mix','project','phone','wood','tone')}
    for letter in 'bdef':
        tones.sample=short.take(letter)
        studio=complete(duration,start)
        wet=studio.mix()
        natural=studio.effects*db(-6.)
        small=signal.sosfilt(signal.butter(2,[320.,6800.],fs=RATE,btype='bandpass',output='sos'),wet.mean(axis=1))[:,None]
        bar=np.zeros_like(natural)
        for row in studio.rows:
            if row['recording']!='bar':continue
            x,p=tones.sample(**{key:row[key] for key in DETAIL})
            index=row['start_sample']
            a=max(0,index)
            b=min(len(bar),index+len(x))
            bar[a:b]+=x[a-index:b-index]
        for label,y in [('mix',wet),('project',wet*.75),('phone',small),('wood',natural),('tone',bar*1.54)]:
            if layers[label]:layers[label].append(np.zeros((at(.118),y.shape[1]),'f'))
            layers[label].append(y*fade(len(y),.018,.042))
        print(letter,round(20.*np.log10(rms(bar)),2),round(rms(wet),4))
    dest=WORK/'scratch'/'compare-notes';dest.mkdir(exist_ok=True)
    for name2,v in layers.items():
        reel=np.concatenate(v,axis=0)
        if abs(reel).max()>1.:raise ValueError((name2,abs(reel).max()))
        if len(reel)>5*RATE:raise ValueError(len(reel))
        sf.write(dest/f'{name}-{name2}.wav',reel,RATE)
if __name__=='__main__':roll(sys.argv[1])
