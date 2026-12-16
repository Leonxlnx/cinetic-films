from findkeys import sources
from groove import *
def choose():
    audition=[]
    for n in sources:
        target=Path('foley')/(n+'.ogg')
        if not target.exists():continue
        x=decode(target)
        peaks=np.sqrt((x*x).mean(axis=1))
        m=peaks[:len(peaks)//48*48].reshape(-1,48).mean(axis=1)
        clicks=sg.find_peaks(m,distance=79,prominence=np.max(m)*.17)[0]
        print(n,len(x)/48000,clicks[:24])
        start=max(0,clicks[0]*48-5300) if len(clicks) else 0
        y=x[start:start+round(2.56*48000)]
        audition.extend([fades(level(y),.003,.045),np.zeros((7680,2))])
    if audition:private('board-keys',np.concatenate(audition),False)
if __name__=='__main__':choose()

