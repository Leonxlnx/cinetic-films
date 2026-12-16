"""Read the public 5.2 manual and Blender source artwork. No captures."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import requests, json, time, hashlib
from bs4 import BeautifulSoup
from urllib.parse import urljoin
DOC='https://docs.blender.org/manual/en/5.2/'
SOURCE='https://raw.githubusercontent.com/blender/blender/v5.2.3/release/datafiles/icons_svg/'
D=P/'refs'
I=P/'source'/'icons'
I.mkdir(exist_ok=True)
session=requests.Session()
def get(url,path=None):
    if path and path.exists():return path.read_bytes()
    try:
        q=session.get(url,timeout=8)
        q.raise_for_status()
        if path:
            if path.suffix=='.svg' and b'<svg' not in q.content[:200]:return None
            path.write_bytes(q.content)
        return q.content
    except Exception as e:
        print(e,flush=True)
        return None
def page(seg):
    url=DOC+seg+'.html'
    path=D/(seg.replace('/','_')+'.json')
    if not path.exists():
        r=get(url)
        if not r:return
        b=BeautifulSoup(r,'html.parser')
        a=b.find('article') or b.find('main') or b
        refs=[urljoin(url,img['src']) for img in a.select('img[src*="_images/"]')]
        doc={'url':url,'title':b.title.text,'text':a.get_text(" ",strip=True),'figures':refs}
        path.write_text(json.dumps(doc,indent=2))
    print(path.stem,[Path(x).name for x in json.loads(path.read_text())['figures']][:12],flush=True)
def icon(k):
    if not k.replace('_','').isalnum():raise ValueError(k)
    get(SOURCE+k+'.svg',I/(k+'.svg'))
def figure(k):
    if '/' in k:raise ValueError(k)
    get(DOC+'_images/'+k,D/k)
if __name__=='__main__':
    for opt in sys.argv[1:]:
        guard.budget(P,10)
        if opt.startswith('icons:'):
            for k in opt[6:].split(','):icon(k)
        elif opt.startswith('fig:'):
            figure(opt[4:])
        else:
            page(opt)

