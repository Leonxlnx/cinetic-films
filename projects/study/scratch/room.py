"""A single physical action heard in four successive layers at print level."""
from pathlib import Path
import sys,json
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import soundfile as sf
import numpy as np
S=P/'scratch'
R=48000
SPOTS={
    'entry':(.371,1.115,[1],[1,4]),
    'choose':(4.846,1.115,[2],[2,3]),
    'arrow':(8.308,1.115,[2],[2,3]),
    'grid':(12.761,1.115,[3],[3,4]),
    'cut':(14.035,1.115,[1],[1,4]),
    'turn':(15.624,1.115,[1],[1,3]),
    'pair':(16.776,1.115,[1],[1,3]),
    'tiles':(18.061,1.115,[3],[1,3]),
    'query':(21.112,1.115,[2,3],[2,3,4]),
    'phrase':(25.021,1.115,[4],[4,5]),
    'slide':(26.766,1.115,[1],[1,3]),
    'fifth':(27.893,1.115,[4],[1,3,4]),
    'axles':(30.764,1.115,[3],[3,4]),
    'ink':(33.734,1.115,[4],[1,3,4]),
    'rise':(36.404,1.115,[1],[1,5]),
    'answer':(37.402,1.115,[2],[1,2,3]),
    'return':(39.115,1.115,[3],[3,4]),
    'leaf':(40.416,1.115,[1],[1,5])}
def spot(key):
    start,duration,first,second=SPOTS[key]
    folder=S/'theorem-f-parts'
    manifest=json.loads((folder/'parts.json').read_text())
    a=round(start*R);n=round(duration*R)
    stems=[sf.read(folder/item['file'],start=a,frames=n,dtype='float32')[0] for item in manifest['parts']]
    fade=np.sin(np.clip(np.arange(n)/(R*.016),0.,1.)*np.pi/2.)**2
    fade=(fade*fade[::-1])[:,None]
    layers=[]
    for group in (first,second,range(1,6),range(6)):
        if layers:layers.append(np.zeros((int(.128*R),2)))
        y=sum(stems[k] for k in group)*fade
        layers.append(y)
    z=np.concatenate(layers,axis=0)
    if len(z)>=5*R:raise ValueError(len(z))
    z*=min(1.,.876/abs(z).max())
    folder=S/'room';folder.mkdir(exist_ok=True)
    sf.write(folder/f'{key}.wav',z,R)
    print(key,start,' / '.join(', '.join(manifest['parts'][k]['file'][3:-4] for k in p) for p in (first,second)))
if __name__=='__main__':spot(sys.argv[1])
