"""Private audition. Compare two precise variations in full musical context."""
from music import *

def compare():
    base=sf.read(C/'music.wav',dtype='float32')[0]
    A=base+accents('C')[0]
    B=base+accents('D')[0]
    block=[]
    for a,b in [(40.8,43.6),(79.5,84.6)]:
        for x in [A,B]:
            y=between(x,sec(a),sec(b),.025,.055).mean(1)
            block.append(y)
            block.append(np.zeros(8400))
    y=np.concatenate(block)
    y=.89*y/max(.0001,np.max(abs(y)))
    sf.write(P/'study'/'mix-choice.wav',signal.resample_poly(y,1,2),24000)
    print('Two pairs. First a slip, then the live return.')

if __name__=='__main__':compare()
