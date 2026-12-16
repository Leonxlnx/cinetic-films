"""Local read-through cache for open assets and first-party references."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
from guard import gentle,budget
gentle()
from bs4 import BeautifulSoup
import requests,json,hashlib,os
from urllib.parse import urljoin
A=ROOT/'assets'
C=ROOT/'cache'
S=ROOT/'audio'
V=ROOT/'review'
def digest(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def get(rel,url,source=None,kind='reference'):
    budget(ROOT)
    path=ROOT/rel
    if not path.resolve().is_relative_to(ROOT):raise ValueError(path)
    path.parent.mkdir(parents=True,exist_ok=True)
    receipt=path.with_suffix(path.suffix+'.json')
    if not path.is_file():
        temp=path.with_suffix(path.suffix+'.part')
        with requests.get(url,timeout=(9,65),stream=True,headers={'User-Agent':'Stellarium-Study/1.0 animation production (local research)'}) as r:
            r.raise_for_status()
            if path.suffix not in ['.html','.htm'] and 'html' in r.headers.get('Content-Type','').lower():raise ValueError(url+' returned HTML')
            with temp.open('wb') as f:
                for part in r.iter_content(131072):f.write(part)
        temp.replace(path)
        doc=dict(path=path.relative_to(ROOT).as_posix(),url=url,source=source or url,kind=kind,bytes=path.stat().st_size,sha256=digest(path))
        receipt.write_text(json.dumps(doc,ensure_ascii=False,indent=2),'utf8')
    else:
        doc=json.loads(receipt.read_text('utf8'))
        if doc['url']!=url or digest(path)!=doc['sha256']:raise ValueError('Changed '+str(path))
    print(path.name,path.stat().st_size,flush=True)
    return path
def html(name,url):
    return BeautifulSoup(get(C/(name+'.html'),url).read_text('utf8'),'html.parser')
def list_links(name,url,terms):
    h=html(name,url)
    links=set()
    for tag in h.find_all(['img','a','audio','video','source','link']):
        u=tag.get('href') or tag.get('src') or tag.get('data-src') or ''
        if not any(t in u.lower() for t in terms):continue
        u=urljoin(url,u).split('#')[0]
        if u not in links:print(u[:260],flush=True);links.add(u)
    return links
PAGES={
'music':('https://www.scottbuckley.com.au/library/the-climb/',['.mp3','download','license']),
'nasa':('https://science.nasa.gov/svs/2024-total-solar-eclipse-imagery/',['svs.gsfc','.jpg','.png','.mov','.mp4']),
'ui':('https://stellarium.org/guide/',['.pdf','.png','svg']),
'brand':('https://stellarium.org/en_GB/',['.png','.jpg','svg']),
}
if __name__=='__main__':
    for name in sys.argv[1:]:
        try:list_links(name,*PAGES[name])
        except Exception as e:print(e)

