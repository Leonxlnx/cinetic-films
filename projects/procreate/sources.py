"""Private research and reproducible licensed source retrieval. Does not publish files."""
import sys
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import json,requests,bs4,time,hashlib
from urllib.parse import urljoin
H='https://help.procreate.com/procreate/handbook/'
F='https://freemusicarchive.org/music/'
B='Loyalty_Freak_Music/ROLLER_DISCO_DANCE_DANCE/Loyalty_Freak_Music_-_ROLLER_DISCO_DANCE_DANCE_-_'
A={
 'funk':F+'holiznacc0/bassic/make-funk/',
 'surf':F+'Loyalty_Freak_Music/WITCHY_BATTY_SPOOKY_HALLOWEEN_IN_SEPTEMBER_/Ghost_Surf_Rock/',
 'last':F+B+'08_Last_Energy_For_The_Day/',
 'west':F+'holiznacc0/left-overs/western-showdown/',
}
s=requests.Session()
ref=D/'refs'
src=D/'src'
for x in [src,ref,D/'stills',D/'review',D/'cache']:x.mkdir(exist_ok=True)
def get(url):
    r=s.get(url,timeout=18)
    r.raise_for_status()
    return r.content
def fma(id,url=None):
    if (src/(id+'.mp3')).exists():return
    url=url or A[id]
    h=bs4.BeautifulSoup(get(url),'html.parser')
    lic=[e['href'] for e in h.select('a[href*="creativecommons.org"]')]
    assert 'https://creativecommons.org/publicdomain/zero/1.0/' in lic or 'https://creativecommons.org/licenses/by/4.0/' in lic or 'https://creativecommons.org/licenses/by/3.0/' in lic,lic
    info=json.loads(h.select_one('[data-track-info]')['data-track-info'])
    print(id,info['artistName'],info['title'],lic,flush=True)
    file=get(info['fileUrl'])
    assert len(file)>200000
    (src/(id+'.mp3')).write_bytes(file)
    (src/(id+'.json')).write_text(json.dumps(dict(**info,lic=lic,sha256=hashlib.sha256(file).hexdigest()),indent=2))
def doc(p,n=4):
    slug=p.split('/')[-1]
    out=ref/(slug+'.html')
    if not out.exists():out.write_bytes(get(H+p))
    h=bs4.BeautifulSoup(out.read_bytes(),'html.parser')
    imgs=[i['data-src'].split('?')[0] for i in h.select('img[data-src]')]
    print(slug,len(imgs),flush=True)
    (ref/(slug+'.txt')).write_text(H+p+'\n'+'\n'.join(imgs),encoding='utf-8')
    for num,url in enumerate(imgs[:n]):
        f=ref/(slug+str(num)+'.'+url.split('.')[-1])
        if not f.exists():
            f.write_bytes(get(url))
def fetch(seq):
    for pt in seq:
        try:
            if '/' in pt:
                a,*k=pt.split(':')
                doc(a,int(k[0]) if k else 4)
            else:fma(pt)
        except Exception as e: print('ERROR',pt,e,flush=True)
if __name__=='__main__':fetch(sys.argv[1:])
