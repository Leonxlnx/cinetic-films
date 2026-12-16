"""Read the sound pages and make a reproducible manifest of credited takes.

Nothing here publishes or submits data. The WAV links and CC0 status are
read from the public track pages. Keep raw source media outside distribution.
"""
from project import *
import re,json,requests,hashlib
import html as markup
import soundfile as sf
BSB='https://bigsoundbank.com/'
SFX={
 '0584':'tennis-ball-bounce-s0584.html',
 '0013':'tissu-s0013.html',
 '1840':'jumping-on-grass-2-s1840.html',
 '3331':'couinement-jouet-1-s3331.html',
 '3325':'zipper-10-s3325.html',
 '0010':'small-bell-s0010.html',
 '0295':'small-bell-4-s0295.html',
 '1547':'dogs-breathing-s1547.html',
 '1798':'whoosh-10-s1798.html',
 '0613':'pen-click-s0613.html',
 '0629':'velcro-tape-s0629.html',
 '1668':'robin-2-s1668.html',
}
def effect(k):
 src=D/f'ref/bsb{k}.html'
 target=D/f'sounds/bsb{k}.wav'
 url=BSB+SFX[k]
 if not src.exists():
  r=requests.get(url,timeout=22)
  r.raise_for_status()
  src.write_bytes(r.content)
 html=src.read_text('utf-8')
 assert 'CC0 (public domain): Free and royalty-free' in html and 'SARDIN' in html, url
 title=markup.unescape(re.search(r'<title>([^<]+)',html)[1].split(' — ')[0])
 exp=r'"contentUrl"\s*:\s*"(https://bigsoundbank\.com/UPLOAD/[^"]+/'+k+r'\.wav)"'
 link=re.search(exp,html)
 if not link:raise ValueError(url+' needs a public WAV link')
 if not target.exists():
  content=requests.get(link[1],timeout=45)
  content.raise_for_status()
  assert content.content[:4]in (b'RIFF',b'RF64')
  target.write_bytes(content.content)
 si=sf.info(target)
 print(k,title,round(si.duration,2),si.samplerate,si.channels,link[1],flush=True)
 return dict(title=title,page=url,license=BSB+'licenses.html',file=link[1],sha256=hashlib.sha256(target.read_bytes()).hexdigest())
def get(keys):
 p=D/'ref/sources.json'
 old=json.loads(p.read_bytes())if p.exists()else {}
 for k in keys:
  try:
   old[k]=effect(k)
   p.write_text(json.dumps(old,indent=2,ensure_ascii=False),'utf-8')
  except Exception as e:print(k,repr(e),flush=True)
if __name__=='__main__':get(sys.argv[1:]or SFX.keys())
