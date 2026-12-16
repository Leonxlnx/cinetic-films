"""Cache public references and licensed recordings with provenance. Build uses only cached data."""
from pathlib import Path
import sys
proj=Path(__file__).resolve().parents[1]
sys.path.insert(1,str(proj.parent))
import guard
guard.gentle()
import json,hashlib,urllib.request as ur,urllib.parse as up,re,html,datetime
ref=proj/'ref'
private=proj/'private'
proof=proj/'proof'
assets=proj/'assets'
def get(slug,url,where=ref,limit=80000000):
 p=where/slug
 info=where/(slug+'.source.json')
 if p.is_file() and info.is_file():
  data=p.read_bytes()
  q=json.loads(info.read_bytes())
  if q['source']!=url:raise ValueError((p,url,q['source']))
  if q['sha256']!=hashlib.sha256(data).hexdigest():raise ValueError('Digest mismatch: '+slug)
  return data
 req=ur.Request(url,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36','Accept':'*/*'})
 with ur.urlopen(req,timeout=22) as r:
  data=r.read(limit+1)
  if len(data)>limit:raise ValueError('Size limit exceeded')
  row={'source':url,'url':r.geturl(),'type':r.headers.get('Content-Type',''),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds'),'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data)}
 p.write_bytes(data)
 info.write_text(json.dumps(row,indent=2)+'\n',encoding='utf-8')
 print(slug,len(data),row['type'],flush=True)
 return data
def page(name,url):return get(name+'.html',url).decode('utf-8','replace')
def cache(name):return (ref/(name+'.html')).read_text(encoding='utf-8')
def links(doc,term=''):
 return list(dict.fromkeys(t for t in (html.unescape(l) for l in re.findall(r'(?:href|src)="(.*?)"',doc)) if term in t))
def raw(name):
 return html.unescape(re.sub(r'\s+',' ',re.sub(r'<.*?>',' ',re.sub(r'(?is)<(script|style)\b.*?</\1>','',cache(name)))))
artist='https://freemusicarchive.org/music/Soularflair/'
record=artist+'cc-by-free-to-use-for-anything-1'
linear='https://linear.app/'
pages={'album':record,'artist':artist+'bio','brand':linear+'brand','triage':linear+'docs/triage','intelligence':linear+'docs/triage-intelligence','cycle':linear+'docs/use-cycles',
  'github':linear+'docs/github','intercom':linear+'docs/intercom','requests':linear+'docs/customer-requests',
  'merge':linear+'changelog/2026-05-21-project-slack-channels','linear':linear,'cc':'https://creativecommons.org/licenses/by/4.0/'}
if __name__=='__main__':
 for name in sys.argv[1:]:
  try:page(name,pages[name])
  except Exception as exc:print(name,str(exc)[:280],flush=True)
