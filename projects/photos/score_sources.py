"""Shortlist intake. Download only explicitly offered CC BY recordings for private review."""
import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import requests,bs4,time,json,hashlib
from urllib.parse import urljoin
FOLDER=ROOT/'audio'

def fetch(slug):
    page=f'https://www.free-stock-music.com/{slug}.html'
    session=requests.Session()
    req=session.get(page,timeout=12);req.raise_for_status()
    doc=bs4.BeautifulSoup(req.content,'html.parser')
    link=doc.select_one('.downloadSingle.mp3-file')
    note=doc.select_one('.creditTextExample')
    if not note or not link or 'download' not in link.get_text().lower():
        print('No unrestricted download offered on this page:',slug)
        return
    credit=note.get_text('\n',strip=True)
    print(slug,credit,flush=True)
    if 'creativecommons.org/licenses/by/' not in credit:
        print('Skipping',slug,flush=True)
        return
    track=urljoin(page,link['href'])
    fp=FOLDER/(slug+'.mp3')
    if not fp.exists():
        r=session.get(track,headers={'Referer':req.url},timeout=30)
        r.raise_for_status()
        assert len(r.content)>500000 and r.headers['content-type'].startswith(('audio/','application/octet-stream'))
        fp.write_bytes(r.content)
    ctx=dict(url=page,audio=track,credit=credit,sha256=hashlib.sha256(fp.read_bytes()).hexdigest())
    fp.with_suffix('.json').write_text(json.dumps(ctx,ensure_ascii=False,indent=2),encoding='utf-8')
    print(fp.name,fp.stat().st_size,flush=True)
if __name__=='__main__':
    for s in sys.argv[1:]:
        try:fetch(s)
        except Exception as e: print('Unavailable',s,e)
        time.sleep(2)

