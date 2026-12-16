from common import *
import numpy as np,soundfile as sf
def cuts(compare='mix',segments=((0.,1.4),(4.34,5.08),(21.1,22.26),(24.8,25.41),(26.87,27.54),(33.16,35.65))):
    rate=24000
    tracks=[[sf.read('refs/'+compare+s+str(i)+'.wav',dtype='float32')[0] for i in range(3)] for s in ('-A-','-')]
    spans=[np.concatenate(t) for t in tracks]
    hold=np.zeros(round(.114*rate))
    review=[]
    for a,b in segments:
        for t in spans:
            k=t[round(a*rate):round(b*rate)].copy()
            ramp=np.linspace(0.,1.,round(.034*rate))
            k[:len(ramp)]*=ramp
            k[-len(ramp):]*=ramp[::-1]
            review.extend((k,hold))
    sf.write('refs/'+compare+'-AB.wav',np.concatenate(review),rate)
if __name__=="__main__":
    cuts()
    cuts('fx',((0.,.75),(4.45,4.99),(33.64,35.46)))
