from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
sys.dont_write_bytecode=True
sys.path.insert(0,str(P.parents[1]/'cinetic-studio'/'scripts'))
import rhythm
import json
import numpy as np
import soundfile as sf
from scipy.signal import resample_poly
from math import gcd
for name in sys.argv[1:]:
    guard.budget(P,10)
    path=P/'music'/(name+'.mp3')
    out=P/'edits'/(name+'.json')
    if not out.exists():
        a=rhythm.analyze(path)
        out.write_text(json.dumps(a))
    a=json.loads(out.read_text())
    rows=a.pop('rows')
    print(name,a)
    with sf.SoundFile(path) as f:
        sr=f.samplerate
        for i in range(0,len(rows),32):
            rr=rows[i:i+32]
            t=rr[0]['source_s']
            dt=rr[-1]['source_s']-t
            rms=np.mean([r['rms_db'] for r in rr])
            low=np.mean([r['bass_db_rel'] for r in rr])
            hit=''.join(['X' if r['attack']>1.3 else 'x' if r['attack']>.9 else '-' if r['attack']>.6 else ' ' for r in rr])
            print(f"{i:4d}  {t:7.3f}s  {rms:5.1f}dB   {low:+5.1f}bass  |{hit}|")
            if name=='Monolithic' and i>=576:
                f.seek(round(t*sr))
                x=f.read(round((dt+60/a['bpm'])*sr),dtype='float32',always_2d=True).mean(axis=-1)
                rate=16000
                div=gcd(rate,sr)
                data=resample_poly(x,rate//div,sr//div)
                sf.write(str(P/'proofs'/(name+str(i)+'.wav')),data,rate)

