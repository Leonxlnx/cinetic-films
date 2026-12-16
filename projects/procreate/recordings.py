"""Catalog and retain the precise asset, artist page and license for selected foley."""
from pathlib import Path
import sys
sys.stdout.reconfigure(errors="replace")
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
import json,requests,re,hashlib
from html import unescape
from urllib.parse import urljoin,urlparse
s=requests.Session()
store=D/'src'/'sound'
store.mkdir(parents=True,exist_ok=True)
def oga(name):
 url='https://opengameart.org/content/'+name
 r=s.get(url,timeout=24)
 if not r.ok:print(r.status_code,name,flush=True);return
 h=r.text
 a=re.findall(r'<a.+?href\s*=\s*["\'](.*?)["\']',h)
 links=[urljoin(url,unescape(z)) for z in a if any(w in z.lower() for w in ['.wav','.ogg','.mp3','.flac','.zip','.7z']) and 'sites/default' in z]
 clean=re.sub(r'\s+',' ',unescape(re.sub(r'<[^>]+>',' ',h)))
 i=clean.find('Author:')
 print(name,clean[max(0,i-42):i+762],links[:10],flush=True)
 if i<0:i=clean.find(name)
 rec=dict(name=name,url=url,assets=links,description=clean[max(0,i-50):i+1620])
 (store/(name+'.json')).write_text(json.dumps(rec,indent=2,ensure_ascii=False),encoding='utf-8')
def download(name,index=0):
 rec=json.loads((store/(name+'.json')).read_text(encoding='utf-8'))
 if not ('CC0' in rec['description'] or 'CC-BY 3.0' in rec['description']):raise ValueError(name)
 url=rec['assets'][index]
 p=store/(name+'-'+str(index)+Path(urlparse(url).path).suffix.lower())
 if p.exists():return p
 r=s.get(url,timeout=47)
 r.raise_for_status()
 if 'text/html' in r.headers.get('Content-Type',''):raise ValueError(url)
 p.write_bytes(r.content)
 rec.setdefault('inventory',{})[p.name]=dict(source=url,sha256=hashlib.sha256(r.content).hexdigest(),size=len(r.content))
 (store/(name+'.json')).write_text(json.dumps(rec,indent=2,ensure_ascii=False),encoding='utf-8')
 print(p.name,p.stat().st_size,flush=True)
 return p
if __name__=='__main__':
 for q in sys.argv[1:]:
  try:
   if ':' in q:
    name,index=q.split(':');download(name,int(index))
   else:oga(q)
  except Exception as e:print(type(e).__name__,e,flush=True)

