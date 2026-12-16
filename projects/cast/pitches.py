"""Locate stable intervals and unstressed little pockets in the actual recording."""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
sys.path.insert(0,str(ROOT))

from score import *
from scipy import fft


def note(frequency):
    note_id=round(69+12*math.log2(frequency/440))
    return ["C","Db","D","Eb","E","F","Gb","G","Ab","A","Bb","B"][note_id%12]+str(note_id//12-1)


def peaks(raw,start):
    spectra=[]
    fft_len=65536
    n=fsec(.439)
    f=fft.rfftfreq(fft_len,1/SR)
    win=np.hanning(n).astype("float32")[:,None]
    for j in np.linspace(.035,.826,7):
        a=fsec(start+j)
        q=raw[a:a+n]*win
        powers=abs(fft.rfft(q,n=fft_len,axis=0,workers=1))**2
        spectra.append(np.mean(powers,axis=1))
    stable=np.percentile(np.stack(spectra),39,axis=0)
    d=[]
    for a,b,n_peaks in [(33,154,3),(154,1140,5)]:
        k=np.nonzero((f>a)&(f<b))[0]
        u=signal.find_peaks(stable[k],distance=7)[0]
        top=k[u[np.argsort(stable[k][u])[::-1][:n_peaks]]]
        d.append(["%s %d/%d"%(note(float(f[j])),round(f[j]),round(10*math.log10(stable[j]))) for j in top])
    return d


def main():
    guard.budget(ROOT,10)
    path=ROOT/"audio"/"master-key.mp3"
    raw=load_source(path,141)
    values={}
    for b in [*range(20),*range(100,104),*range(80,90)]:
        values[b]=peaks(raw,SOURCE+b*BAR)
        print(b,*values[b][0][:2],"|",*values[b][1][:4])
    (ROOT/"review"/"pitches.json").write_text(json.dumps(values,indent=2),"utf8")


if __name__=="__main__":
    main()
