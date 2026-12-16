"""Read the underlying song's metrical grid and prepare the working example."""
from audition import *
import gc

RATE=48000
PERIOD=60/124
OFFSET=.037
TRACK='music/miami-spice.mp3'
SAMPLE_START=505.
SAMPLE_LENGTH=20.
SAMPLE_COUNT=320

def sec(k):return OFFSET+PERIOD*k
def index(k):return round(RATE*sec(k))
def music():
    guard.budget(ROOT,10)
    return decode(TRACK)
def segment(data,start,n):
    return data[index(start):index(start+n)].copy()
def private(name,data,normal=True):
    # Small mono files to listen through the tool without exposing raw sourced audio.
    if normal:data=level(data,48000,-17.)
    if data.ndim==2:data=data.mean(axis=1)
    data=sg.resample_poly(data,1,2)
    sf.write('proof/'+name+'.wav',data,24000)

def make_sample(data):
    raw=segment(data,SAMPLE_START,SAMPLE_LENGTH)
    raw=fades(raw,.012,.06)
    raw=level(raw,48000,-16.)
    sf.write('wave/sample.wav',raw,48000,subtype='PCM_24')
    # Signed, separately sampled peaks. The preview envelope uses robust peaks so
    # a single loud click won't dominate the whole waveform.
    peaks=[]
    details=[]
    for part in np.array_split(raw,SAMPLE_COUNT,axis=0):
        y=part.mean(axis=1)
        p95,p05=np.quantile(y,[.975,.025])
        upper=max(.00001,.26*np.max(y)+.74*p95)
        lower=max(.00001,.26*np.max(-y)-.74*p05)
        rms=np.sqrt(np.mean(y*y))
        centroid=np.sqrt(np.mean(np.diff(y)**2))
        peaks.append([upper,lower])
        details.append([rms,centroid])
    a=np.asarray(peaks)
    d=np.asarray(details)
    a/=np.quantile(a,.996)
    a=np.maximum(a,.031)
    a=np.clip(a**1.18,.018,1.)
    d=np.clip(d/np.quantile(d,.998,axis=0),.005,1.)
    doc=dict(title='Miami Spice',artist='Grumplefunk',rate=48000,frames=len(raw),
        startBeat=SAMPLE_START,beats=SAMPLE_LENGTH,peaks=a.round(5).tolist(),tone=d.round(5).tolist())
    exportjson('wave/record.json',doc)
    print('sample',len(raw),len(raw)/48000,np.quantile(a,[.01,.10,.25,.5,.75,.9,.99]))
    s=' .:-=+*#%@'
    print('shape',''.join(s[min(9,int(x*10))] for x in a.mean(axis=1)))
    guard.budget(ROOT,10)

def sketchs(data):
    for k,n in [(496,24),(516,24),(280,24),(360,24),(404,24),(652,24),(688,24),(52,24)]:
        block=segment(data,k,n)
        private('cue-'+str(k),fades(block,.004,.03))
    # Check attacks and small swung subdivisions at actual sample positions.
    for k in (500,507,508,515,516,523,524,690,696,700,704,708,712):
        print('beat',k,round(sec(k),3))
        cap=segment(data,k,1)
        bands=[np.round(np.sqrt(np.mean(s**2))*220).astype(int) for s in np.array_split(cap,32)]
        print(' '.join(str(q) for q in bands))
    guard.budget(ROOT,10)

def noises():
    block=[]
    for path in sorted(Path('foley').glob('*.mp3')):
        z=decode(path)
        # Compare actual onsets from a quiet leading edge
        t=np.sqrt((z*z).mean(axis=1))
        t=t[:len(t)//48*48].reshape(-1,48).mean(axis=1)
        maxima=sg.find_peaks(t,distance=44,prominence=np.max(t)*.12)[0]
        on=float(np.argmax(t>np.max(t)*.04))/1000.
        peak=float(t.argmax())/1000.
        print(path.name,'len',round(len(z)/48000,3),'first',on,'max',peak,'strong',maxima[:12])
        if len(z)<24000:z=np.pad(z,((0,24000-len(z)),(0,0)))
        brief=fades(level(z[:48000*2]),.002,.08)
        block.extend([brief,np.zeros((7200,2))])
    private('materials',np.concatenate(block),False)

if __name__=='__main__':
    data=music()
    make_sample(data)
    if 'sketch' in sys.argv:sketchs(data)
    if 'foley' in sys.argv:noises()
    size()

