from base import *
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import requests,re

def fetch(url,name,referer=None,group=RAW,cap=22):
    target=group/name
    assert target.resolve().is_relative_to(H)
    if target.is_file():return target
    headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/145.0.0.0 Safari/537.36'}
    if referer:headers['Referer']=referer
    room()
    with requests.get(url,timeout=(8,18),headers=headers,stream=True)as r:
        r.raise_for_status()
        kind=r.headers.get('Content-Type','')
        if target.suffix!='.html' and 'html' in kind.lower():raise ValueError((url,kind))
        pending=target.with_suffix('.stream')
        with pending.open('wb') as out:
            for chunk in r.iter_content(65536):
                if out.tell()>cap*2**20:raise ValueError('Large asset')
                out.write(chunk)
        pending.replace(target)
        save(target.with_suffix(target.suffix+'.json'),dict(source=url,location=r.url,referrer=referer,kind=kind,name=here(target),bytes=target.stat().st_size,sha256=sign(target)))
        return target
def soup(path):return BeautifulSoup(path.read_text('utf8'),'html.parser')

pages={
 'announcement':'https://openai.com/index/codex-for-almost-everything/',
 'launch':'https://openai.com/index/introducing-the-codex-app/',
 'product':'https://openai.com/codex/',
 'browser':'https://learn.chatgpt.com/docs/browser',
 'brand':'https://openai.com/brand/'
}
def scan(name,url):
    page=fetch(url,name+'.html',cap=10)
    doc=soup(page)
    media=[]
    for tag in doc.find_all(['img','video','source','picture','track','og:image','a']):
        value=tag.get('src') or tag.get('poster')or tag.get('href')
        if not value or tag.name=='a'and not re.search(r'\.(zip|svg|png|jpg|webp|mp4)(?:\?|$)',value):continue
        media.append([tag.name,urljoin(url,value),tag.get('alt','')])
    extra=list(dict.fromkeys(re.findall(r'https://[^"< \\\\]+?\.(?:mp4|svg|webp|png|gif|m3u8)',page.read_text('utf8'))))
    save(SEE/(name+'-assets.json'),dict(media=media,extra=extra))
    print(name,len(media),len(extra),[(j,q[1].split('/')[-1][:42])for j,q in enumerate(media)if re.search('codex|annotat|browser|front.end|comment',repr(q),re.I)][:12],flush=True)
if __name__=='__main__':
    for name in sys.argv[1:]or pages:
        try:scan(name,pages[name])
        except Exception as e:print(name,str(e)[:150],flush=True)
