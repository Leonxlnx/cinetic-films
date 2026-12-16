"""Restore CC0 contact and water takes from the publisher's public download links."""
from common import *
import requests
import re
import soundfile as sf
from scipy import signal
PAGES=['finger-on-smartphone-s2650','small-waves-and-beach-1-s1446','water-blop-2-s3428','splash-small-1-s1529']
def main():
    s=requests.Session()
    for slug in PAGES:
        n=slug[-4:]
        p=H/'recordings'/f'{n}.wav'
        if not p.exists():
            u=f'https://bigsoundbank.com/{slug}.html'
            rs=s.get(u,timeout=10)
            rs.raise_for_status()
            assert 'CC0' in rs.text
            match=re.search(r'"contentUrl"\s*:\s*"(https://bigsoundbank\.com/UPLOAD/[^"]+?\.wav)"',rs.text)
            if not match:
                print(f'No posted link for {n}');continue
            u2=match[1]
            take=s.get(u2,timeout=15,headers={'Referer':u})
            if take.content[:4] not in (b'RIFF',b'RF64'):
                print('no PCM',take.status_code,u2)
                continue
            p.write_bytes(take.content)
            p.with_suffix('.json').write_text(json.dumps(dict(page=u,url=u2,sha256=hashlib.sha256(take.content).hexdigest(),license='CC0 1.0'),indent=2))
        data,sr=sf.read(p,always_2d=True,dtype='float32')
        x=data.mean(axis=1)
        nframes=round(.001*sr)
        y=np.mean(np.square(x[:len(x)//nframes*nframes].reshape(-1,nframes)),axis=1)
        mx=20*np.log10(abs(x).max()+1e-10)
        peaks=signal.find_peaks(y,distance=125 if n=='2650' else 1480,height=.035*np.max(y))[0]
        peaks=peaks[np.argsort(-y[peaks])][:12]
        print(n,round(len(x)/sr,3),data.shape,sr,round(mx,2),'dBFS',nframes,flush=True)
        for t in peaks:
            lead=np.where(y[max(0,t-24):t]>.024*y[t])[0]
            print('{:7.4f} s peak {:6.2f} dBFS attack {:7.4f}'.format(t*nframes/sr,10*np.log10(y[t]+1e-15), (t-24+lead[0] if len(lead) else t)*nframes/sr))
if __name__=='__main__':main()
