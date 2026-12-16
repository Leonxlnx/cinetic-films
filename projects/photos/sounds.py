from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import requests,bs4,time,json,re
from hashlib import sha256
sources={307:'triggering-camera',308:'two-triggers-camera',11:'camera',2818:'instamatic-winder-2',1428:'impatient-finger-tapping-2',3022:'old-camera-trigger'}
def intake(k):
    u=f'https://bigsoundbank.com/{sources[k]}-s{k:04}.html'
    html=requests.get(u,timeout=12);html.raise_for_status()
    doc=bs4.BeautifulSoup(html.content,'html.parser')
    ld=[json.loads(t.string) for t in doc.select('script[type="application/ld+json"]')]
    info=next(d for d in ld if d.get('@type')=='AudioObject')
    txt=' '.join(doc.get_text(' ',strip=True).split())
    if not ('CC0' in txt and info['isAccessibleForFree']): raise ValueError('Check license')
    artist=re.search(r'Author:?\s*(.{1,55})',txt)
    wav=next(t['contentUrl'] for t in info['encoding'] if t['encodingFormat']=='audio/wav')
    resp=requests.get(wav,timeout=12);resp.raise_for_status()
    assert resp.content.startswith(b'RIFF')
    fp=ROOT/'audio'/f'{k:04}.wav'
    fp.write_bytes(resp.content)
    credit=dict(source=u,url=wav,summary=info['description'],creator=artist[1].lstrip(': ').split(' Sound number')[0] if artist else info['author']['name'],metadata_author=info['author']['name'],license=info['license'],sha256=sha256(resp.content).hexdigest())
    fp.with_suffix('.json').write_text(json.dumps(credit,indent=2))
    print(fp.name,credit['creator'],credit['metadata_author'],len(resp.content),flush=True)
if __name__=='__main__':
    for k in (list(map(int,sys.argv[1:])) or list(sources)):
        try:intake(k)
        except Exception as e: print(k,repr(e))
        time.sleep(1.2)
