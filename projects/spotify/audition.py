"""Find a CC BY master at the author's posted link for this one study."""
import sys, os, re, hashlib, subprocess, json, urllib.parse
from pathlib import Path
H=Path(__file__).resolve().parent
sys.path.insert(0,str(H.parent))
import guard
guard.gentle()
import requests, bs4
session=requests.Session()
for track in sys.argv[1:]:
    p=H/'recordings'/f'{track}.mp3'
    meta=p.with_suffix('.json')
    if not p.exists():
        page=f'https://www.free-stock-music.com/{track}.html'
        rs=session.get(page,timeout=10)
        rs.raise_for_status()
        soup=bs4.BeautifulSoup(rs.content,'html.parser')
        link=soup.find('a',href=re.compile(r'.*\.mp3$'))
        if not link:
            print('No mp3 found', track, flush=True)
            continue
        terms=soup.find('a',href=re.compile(r'https?://creativecommons.org/licenses/by/[34]\.0/'))
        if not terms:
            print('No CC BY found', track, flush=True)
            continue
        u=urllib.parse.urljoin(rs.url,link['href'])
        print(u,terms['href'],flush=True)
        a=session.get(u, headers={'Referer':rs.url},timeout=20)
        if 'audio' not in a.headers.get('Content-Type','') and a.content[:3]!=b'ID3':
            print('not audio',track,a.status_code,a.url,a.headers.get('Content-Type',''),flush=True)
            continue
        p.write_bytes(a.content)
        meta.write_text(json.dumps(dict(page=page,url=u,sha256=hashlib.sha256(a.content).hexdigest(),license=terms['href']),indent=2))
    print(p, p.stat().st_size,flush=True)
