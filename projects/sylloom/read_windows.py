"""Short private local readings. These files are never imported by the film."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent)); import guard; guard.gentle()
sys.path.insert(0,str(P.parents[1]/'work/nine')); import detail
import numpy as np
import soundfile as sf
D=P/'study'
def read(i,ranges,zoom,audio):
    guard.budget(P,10)
    detail.sheet(i,ranges, width=212, cols=5,target=D/f'overview-{i}.jpg')
    detail.sheet(i,zoom, width=244, cols=6,target=D/f'edge-{i}.jpg')
    detail.inspect(i,zoom)
    x=np.load(detail.base/i/'mono.npy',mmap_mode='r')
    sf.write(D/f'sound-{i}.wav',np.hstack([x[round(a*24000):round(b*24000)] for a,b in audio]),24000)
if __name__=='__main__':
    read('7',[(0,100,5),(315,365,5),(520,580,6)],[(22,34,1),(63,81,1),(342,348,1)],[(0,2.1),(5,6.6),(8.2,10.5)])
    read('8',[(0,80,4),(307,367,4),(391,421,6)],[(28,40,1),(347,359,1),(391,409,1)],[(0,2.8),(10.2,14.4)])
    read('6',[(67,148,5),(285,355,5),(355,400,5)],[(126,138,1),(345,357,1),(379,391,1)],[(2.4,5.1),(9.8,13.3)])
