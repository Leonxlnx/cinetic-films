"""Download selected CC BY tracks from the artist. Private listening only."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import requests, subprocess, hashlib, json
from bs4 import BeautifulSoup
from urllib.parse import urlparse, urljoin
import soundfile as sf
from scipy.signal import resample_poly
import numpy as np
from math import gcd

def fetch(genre,*indices):
    url='https://www.nihilore.com/'+genre
    resp=requests.get(url,timeout=10)
    resp.raise_for_status()
    doc=BeautifulSoup(resp.text,'html.parser')
    links={a.text.strip():a['href'] for a in doc.select('a[href*="mp3"]') if a.text.strip()!='Download'}
    print(genre,list(enumerate(links)),flush=True)
    for i in indices:
        guard.budget(ROOT,10)
        name=list(links)[i]
        href=urljoin(url,links[name])
        title=''.join(c for c in name if c.isalnum())
        dest=ROOT/'music'/(title+'.mp3')
        print(name,href,flush=True)
        if not dest.exists():
            if urlparse(href).netloc not in ('www.nihilore.com','james-opie.squarespace.com','jay-opie.squarespace.com'):continue
            r=requests.get(href,timeout=12)
            if r.status_code!=200 or not (r.content.startswith(b'ID3') or r.content[0]==255):
                print(r.status_code,r.url,'skipped',flush=True)
                continue
            dest.write_bytes(r.content)
            meta=dict(name=name,page=url,origin=href,sha256=hashlib.sha256(r.content).hexdigest(),
                      terms='https://www.nihilore.com/license',credit='https://www.nihilore.com/crediting')
            dest.with_suffix('.json').write_text(json.dumps(meta,indent=2))
        with sf.SoundFile(str(dest)) as f:
            sr=f.samplerate
            total=len(f)/sr
            print(f'{sr} Hz, {total:5.1f}s, {f.channels}ch',flush=True)
            excerpts=[]
            for start in [0.09,0.28,0.60,0.81]:
                t=round(len(f)*start)
                f.seek(t)
                x=f.read(int(3.2*sr),dtype='float32',always_2d=True).mean(axis=-1)
                x[0:300]*=np.linspace(0,1,300)
                x[-300:]*=np.linspace(1,0,300)
                excerpts.extend([x,np.zeros(3000)])
            rate=16000
            div=gcd(rate,sr)
            data=resample_poly(np.concatenate(excerpts),rate//div,sr//div)
            sf.write(str(ROOT/'proofs'/(title+'.wav')),data,rate)

if __name__=='__main__':
    for opt in sys.argv[1:]:
        genre,*indices=opt.split(',')
        try:fetch(genre,*map(int,indices))
        except (requests.RequestException,ValueError,RuntimeError) as e:
            print(e,flush=True)


