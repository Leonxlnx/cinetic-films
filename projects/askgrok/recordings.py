"""Download only the selected licensed mp3s from the artist's own download links."""
from evidence import *
from urllib.parse import urlparse
import re
MUSIC=P/'sources/audio'
AUD=P/'audition'
ROOT='https://www.nihilore.com/'
def listing(key):
    page=source(ROOT+key,key)
    if not page:return []
    entries=[]
    for link in page.select('a[href]'):
        if '.mp3' not in link['href'].lower():continue
        name=link.get_text(strip=True)
        if name.lower()=='download':continue
        entries.append((name,urljoin(ROOT,link['href'])))
    return entries
def fetch(key,index):
    title,url=listing(key)[index]
    slug='-'.join(re.findall('[0-9a-z]+',title.lower()))
    track=MUSIC/(slug+'.mp3')
    if not track.exists():
        r=requests.get(url,timeout=22)
        r.raise_for_status()
        assert 'html' not in r.headers.get('Content-Type','') and len(r.content)>200000
        track.write_bytes(r.content)
        data=dict(title=title,url=url,page=ROOT+key,license=ROOT+'license',
                  download=str(r.url),sha256=hashlib.sha256(r.content).hexdigest())
        track.with_suffix('.json').write_text(json.dumps(data,indent=2),encoding='utf-8')
    print(slug,round(track.stat().st_size/1024/1024,2),flush=True)
if __name__=='__main__':
    guard.budget(P,10)
    MUSIC.mkdir(exist_ok=True,parents=True)
    for arg in sys.argv[1:]:
        try:
            if ':' not in arg:print(arg,' '.join(f'{i}={nm}' for i,(nm,_) in enumerate(listing(arg)) if i<32),flush=True)
            else:
                key,i=arg.split(':')
                fetch(key,int(i))
        except Exception as exc:print(str(exc)[:240],flush=True)
