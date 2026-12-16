"""Authorized publisher WAV originals from the BigSoundBank catalog. These files stay local."""
import urllib.request as web
from studio import *
import soundfile as sf
from scipy import signal
import io
find={
    "1384": "https://bigsoundbank.com/drops-of-water-1-s1384.html",
    "1824": "https://bigsoundbank.com/ratchet-tensioner-s1824.html",
    "1864": "https://bigsoundbank.com/zip-9-s1864.html",
    "2084": "https://bigsoundbank.com/chimes-dream-6-s2084.html",
    "0901": "https://bigsoundbank.com/manual-winch-1-s0901.html",
    "1250": "https://bigsoundbank.com/news-paper-pages-s1250.html",
    "0007": "https://bigsoundbank.com/clock-s0007.html",
    "3022": "https://bigsoundbank.com/old-camera-trigger-s3022.html",
    "0307": "https://bigsoundbank.com/triggering-camera-s0307.html"
}
def record(k,url):
    uri='https://bigsoundbank.com/UPLOAD/bwf-en/'+k+'.wav'
    path=A/('bsb'+k+'.wav')
    if not path.exists():
        r=web.Request(uri,headers={'User-Agent':'CineticStudio/3.0 (Grok Bot independent film, CC0 sound lookup)'})
        with web.urlopen(r,timeout=22) as resp:
            body=resp.read(16*1024*1024)
        assert body.startswith(b'RIFF') and body[8:12]==b'WAVE',body[:44]
        sf.info(io.BytesIO(body))
        path.write_bytes(body)
    x,sr=sf.read(path,dtype='float32',always_2d=True)
    env=np.abs(x).max(axis=1)
    peak=int(np.argmax(env))
    onsets=signal.find_peaks(env,height=np.max(env)*.225,distance=.113*sr)[0]
    print(k,round(len(x)/sr,3),sr,peak,round(peak/sr,5),np.round(onsets[:14]/sr,4))
    return dict(author={'3022':'Cyanid Films','0307':'DenisChardonnet'}.get(k,'Joseph SARDIN'),licence='CC0',sourcePage=url,wav=uri,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
if __name__=='__main__':
    items={}
    for k,url in find.items():
        try:items[k]=record(k,url)
        except Exception as e:print(k,repr(e),flush=True)
    (A/'recordings.json').write_text(json.dumps(items,indent=2),encoding='utf8')
