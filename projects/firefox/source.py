"""Material log and links for local editorial reference and preparation only."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.append(str(ROOT.parent))
import guard
guard.gentle()
import json, hashlib, re, time
from urllib.parse import urljoin
from datetime import datetime, timezone
from bs4 import BeautifulSoup
import requests

def grab(url,p,refresh=False,timeout=22):
    out=ROOT/p
    safe=out.resolve().is_relative_to(ROOT.resolve())
    if not safe:raise ValueError(p)
    if refresh or not out.exists():
        r=requests.get(url,timeout=timeout)
        r.raise_for_status()
        data=r.content
        out.parent.mkdir(parents=True,exist_ok=True)
        out.write_bytes(data)
        print(f'{out.relative_to(ROOT)} {len(data):,} bytes',flush=True)
        stamp=datetime.now(timezone.utc).isoformat(timespec='seconds')
        receipt=dict(file=str(out.relative_to(ROOT)),bytes=len(data),url=url,utc=stamp,sha256=hashlib.sha256(data).hexdigest())
        with (ROOT/'material.jsonl').open('a',encoding='utf-8') as fp:
            fp.write(json.dumps(receipt)+'\n')
    return out

def page(url,k):
    src=grab(url,'refs/'+k+'.html')
    return BeautifulSoup(src.read_bytes(),'html.parser')
def entries(k):
    return BeautifulSoup((ROOT/'refs'/(k+'.html')).read_bytes(),'html.parser')

doc='https://support.mozilla.org/en-US/kb/'
noaa='https://oceanexplorer.noaa.gov/multimedia/'
fma='https://freemusicarchive.org/music/1000-handz/cc-by-free-to-use-'
pages={
 'reps':fma+'electronicgaming-instrumentals/reps/',
 'shogun':fma+'drum-bass-instrumentals/shogun/',
 'legendary':fma+'drum-bass-instrumentals/legendary/',
 'cross':noaa+'video-playlist-best-jellyfish/',
 'alt':noaa+'crossota-jelly/',
 'other':noaa+'okeanos-explorations-ex2107-gallery-media-dive03-jellyfish/',
 'split':doc+'split-view-firefox',
 'side':doc+'use-sidebar-access-tools-and-vertical-tabs',
 'pip':doc+'about-picture-picture-firefox',
 'group':doc+'tab-groups',
 'shot':doc+'take-screenshots-firefox',
 'translate':doc+'website-translation',
 'find':doc+'search-contents-current-page-text-or-links',
 'home':doc+'customize-items-on-firefox-new-tab-page',
 'read':doc+'firefox-reader-view-clutter-free-web-pages',
}
def fetch(k):
    src=page(pages[k],k)
    print(k,src.title.get_text(strip=True),flush=True)
    if pages[k].startswith(fma):
        for elm in src.find_all('a',href=True):
            if any(w in elm['href'] for w in ['download','license','mp3','play/']):print(elm['href'][:160])
        print([(i.start(),str(src)[i.start()-120:i.start()+8]) for i in list(re.finditer('mp3',str(src)))[:3]])
    if pages[k].startswith(noaa):
        for a in src.find_all('a',href=True):
            if '.mp4' in a['href']:print(a['href'])
    if pages[k].startswith(doc):
        for i,elm in enumerate(src.find_all('img',src=True)):
            if 'sumo' in elm['src'] and ('gallery' in elm['src'] or 'uploads' in elm['src']):
                print(i,elm.get('alt','-'),elm['src'].rsplit('/',1)[1])
    return src
if __name__=='__main__':
    for key in sys.argv[1:]:
        try:fetch(key)
        except Exception as e: print(key,repr(e),flush=True)

