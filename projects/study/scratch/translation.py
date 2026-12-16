"""Compare full mix and small-speaker band against the actual dialogue."""
from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
WORK=HERE.parent
sys.path.insert(0,str(WORK));sys.path.insert(0,str(WORK.parent))
import guard
guard.gentle()
from tones import decode,np,RATE,signal,at,fade,rms,db,sf
WINDOWS={
  'book':[(.416,.66),(2.834,.75),(3.581,.598),(5.031,.862),(6.072,.98)],
  'submit':[(8.431,.932),(9.615,.986),(12.348,.624),(20.902,.824),(21.751,.604)],
  'paper':[(13.014,.711),(15.683,.754),(16.957,.924),(18.135,1.083),(19.613,.698)],
  'pieces':[(23.828,1.127),(25.103,1.029),(26.871,.941),(28.255,1.024)],
  'four':[(30.745,1.534),(33.305,.687),(34.086,.735),(35.111,.729),(36.492,.646)],
  'solved':[(37.272,1.506),(39.394,.616),(40.162,1.782)],
  'hold':[(40.985,3.8)],
}
def make(section,loaded=None):
    clips=WINDOWS[section]
    path=HERE/'theorem-f.mp4'
    layers={v:[] for v in ('sum','phone','left','right','stereo')}
    for t,sec in clips:
        raw=decode(path,t,sec) if loaded is None else loaded[at(t):at(t+sec)]
        n=len(raw)
        lo=signal.sosfilt(signal.butter(2,[280.,6600.],fs=RATE,btype='bandpass',output='sos'),raw,axis=0)
        hi=signal.sosfilt(signal.butter(2,[360.,8500.],fs=RATE,btype='bandpass',output='sos'),raw,axis=0)
        mono=np.mean(raw,axis=1,keepdims=True)
        narrow=np.mean(lo,axis=1,keepdims=True)
        left,right=hi[:,:1],hi[:,1:]
        phase=np.corrcoef(raw.T)[0,1]
        print(t,'L,R',round(phase,2),'sum',round(20.*np.log10(rms(mono)/rms(raw)),2),
              'phone',round(20.*np.log10(rms(narrow)/rms(lo)),2))
        for name,signal0 in [('sum',mono),('phone',narrow),('left',left),('right',right),('stereo',raw)]:
            if layers[name]:layers[name].append(np.zeros((at(.113),signal0.shape[1]),'f'))
            layers[name].append(signal0*fade(n,.018,.034))
    target=HERE/'translation';target.mkdir(exist_ok=True)
    for name,pieces in layers.items():
        reel=np.concatenate(pieces,axis=0)*.81
        if abs(reel).max()>1.:raise ValueError((name,abs(reel).max()))
        if len(reel)>5*RATE:raise ValueError(len(reel))
        sf.write(target/f'{section}-{name}.wav',reel,RATE)
if __name__=='__main__':
    if sys.argv[1]=='--all':
        full=decode(HERE/'theorem-f.mp4')
        for chapter in WINDOWS:make(chapter,full)
    else:make(sys.argv[1])
