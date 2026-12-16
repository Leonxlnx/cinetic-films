"""Read-only local input and software inventory. Publish credits.md only."""
from machine import *
from media import *
from importlib.metadata import version as software
import cv2
cv2.setNumThreads(1)
cv2.ocl.setUseOpenCL(False)
def evidence():
    root='assets/'
    paths=['sounds/stellar.mp3',root+'hankengrotesk.ttf',root+'hankengrotesk-OFL.txt']
    paths+=[root+'perplexity-'+p+'-offwhite.svg' for p in ('wordmark','symbol')]
    docs={}
    for source in ('drop','sink','cave','liq','deep'):
        base='ref/cache/'+source
        note=json.loads((P/(base+'.json')).read_text(encoding="utf-8-sig"))
        assert note['sha256']==file_sha(P/(base+'.wav'))
        paths.append(base+'.wav')
        docs[base+'.wav']=note['public_button']
    docs['sounds/stellar.mp3']=json.loads((P/'ref/stellar.json').read_text(encoding="utf-8-sig"))['url']
    packages={k:software(k) for k in 'numpy scipy soundfile pyloudnorm Pillow moderngl skia-python uharfbuzz fonttools psutil requests beautifulsoup4'.split()}
    packages['OpenCV']=cv2.__version__
    payload=dict(date=heartbeat(),packages=packages,python=sys.version.split()[0],ffmpeg=version().split(' Copyright')[0],
           sources=[dict(file=f,sha256=file_sha(P/f),bytes=(P/f).stat().st_size,
              **({'source':docs[f]} if f in docs else {})) for f in paths])
    return payload
if __name__=="__main__":
    data=evidence()
    jsonfile(P/'inputs.json',data)
    for d in data['sources']:print(d['sha256'][:14],d['file'],d['bytes'])
