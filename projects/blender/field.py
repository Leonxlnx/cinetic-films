"""Download selected real mechanical contacts from their public source pages.
Keep the originals private and edit only into the combined score."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
sys.path.insert(0,str(P.parents[1]/'cinetic-studio'/'scripts'))
sys.dont_write_bytecode=True
import guard
guard.gentle()
import requests, re, json, hashlib, io
import numpy as np
from bs4 import BeautifulSoup
import soundfile as sf
from scipy.signal import resample_poly
from math import gcd
import rhythm

pages={'0011':'camera','0307':'triggering-camera','2941':'servomotor-4-180-1',
       '2923':'servomotor-3-20-1','0029':'computer-mouse','1742':'apple-magic-mouse-single-click',
       '0036':'switch-desk-lamp'}
R=P/'music'/'contacts'
R.mkdir(exist_ok=True)
session=requests.Session()
def download(k,url):
    cache=R/(k+'.wav')
    meta=cache.with_suffix('.json')
    if cache.exists() and meta.exists():return cache
    res=session.get(url,timeout=10)
    res.raise_for_status()
    doc=BeautifulSoup(res.content,'html.parser')
    title=doc.select_one('h1').get_text(' ',strip=True)
    if 'CC0 (public domain)' not in doc.get_text(' ',strip=True):
        raise ValueError(k+' lacks an explicit CC0 statement')
    urls=re.findall(r'"contentUrl"\s*:\s*"(https://bigsoundbank.com/UPLOAD/[^"]+?\.wav)"',res.text)
    if not urls:raise ValueError(k+' has no public WAV file')
    href=urls[0]
    audio=session.get(href,timeout=10)
    audio.raise_for_status()
    if not audio.content.startswith(b'RIFF'):raise ValueError(k+' WAV failed')
    cache.write_bytes(audio.content)
    author=(doc.select_one('a[href*="josephsardin.fr"]') or doc.select_one('h1')).get_text(' ',strip=True)
    detail=dict(page=res.url,title=title,author=author,recording=href,terms='https://bigsoundbank.com/licenses.html',
                license='CC0 1.0',sha256=hashlib.sha256(audio.content).hexdigest())
    meta.write_text(json.dumps(detail,indent=2))
    print(k,title.encode('ascii','ignore'),author,flush=True)
    return cache
def fetch():
    combined=[]
    for k,slug in pages.items():
        guard.budget(P,10)
        try:
            path=download(k,f'https://bigsoundbank.com/{slug}-s{k}.html')
            x,sr=sf.read(path,dtype='float32',always_2d=True)
            x=x.mean(axis=1)
            div=gcd(48000,sr)
            x=resample_poly(x,48000//div,sr//div)
            peaks=rhythm.take(x)
            print(k,f'{len(x)/48000:.2f} s',peaks[:8],flush=True)
            path.with_suffix('.onsets.json').write_text(json.dumps(peaks))
            combined.extend([x*.80/max(.0001,np.max(abs(x))),np.zeros(11040)])
        except Exception as e:print(k,str(e).encode('ascii','ignore'),flush=True)
    if combined:
        y=resample_poly(np.concatenate(combined),1,3)
        sf.write(P/'proofs'/'contacts.wav',y,16000)
if __name__=='__main__':fetch()

