from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from score import *
keys=['metal','stamp','key','space','ui/click_001','ui/click_003','ui/click_005','ui/select_001','ui/select_004','ui/tick_001','ui/scroll_002','ui/switch_002']
seq=[]
for k in keys:
    z=load(k)
    x=np.abs(z).max(1)
    env=x[:len(x)//48*48].reshape((-1,48)).max(1)
    peaks=signal.find_peaks(env,distance=22,prominence=.015)[0]
    peaks=peaks[np.argsort(-env[peaks])[:5]]
    print(k,'len/first/peak/rms',round(len(x)/48000,3),round(np.argmax(x>.08*x.max())/48000,4),round(np.argmax(x)/48000,4),round(20*np.log10(rms(x)),2),' - ',[(int(a),round(float(env[a]),3)) for a in peaks])
    if k=='metal':
        t=np.argmax(x)
        seq.extend([z[max(0,t-3200):t+32800],np.zeros((3600,2),'f')])
    else:seq.extend([z[:22000],np.zeros((3500,2),'f')])
sf.write(S/'test.wav',np.vstack(seq),RATE)
for k in ['paper','sand','grind']:
    z=load(k)
    env=np.abs(z[:len(z)//48*48]).reshape((-1,96)).max(1)
    peaks=signal.find_peaks(env,distance=189,prominence=.043)[0]
    peaks=peaks[np.argsort(-env[peaks])[:24]]
    print(k,len(z)/48000,[(int(a),round(float(env[a]),3)) for a in sorted(peaks)])
a=decode(D/'resonance.mp3',FIRST,43.2)
r=np.sqrt((a.reshape((-1,at(.6)*2))**2).mean(1))
print('Music dB',[(round(i*.6,1),round(float(20*np.log10(v)),1)) for i,v in enumerate(r)])
