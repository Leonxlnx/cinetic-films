"""Download the cited recordings from their public, licensed source pages."""
from pathlib import Path
import sys
P=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
import hashlib,json,requests,re
from bs4 import BeautifulSoup
session=requests.Session()
SOUNDS=['gulls-on-the-harbor-s2573','metro-stopping-and-leaving-s3043','passage-of-a-train-6-s3416','train-door-beeps-s3343','whoosh-3-s1795','bell-of-a-level-crossing-s0899']
out=P/'audio'/'field'
out.mkdir(parents=True,exist_ok=True)
def source(ref):
    id=ref[-4:];url='https://bigsoundbank.com/'+ref+'.html'
    request=session.get(url,timeout=18)
    request.raise_for_status()
    soup=BeautifulSoup(request.content,'html.parser')
    data=[json.loads(x.string) for x in soup.select('script[type="application/ld+json"]') if 'AudioObject' in x.get_text()][0]
    copy=' '.join(soup.stripped_strings)
    assert 'CC0 (public domain)' in copy and data['isAccessibleForFree']
    (out/(id+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
    candidates=[d for d in data['encoding'] if d['contentUrl'].split('.')[-1] in ('flac','wav','mp3')]
    order=['flac','wav','mp3']
    for d in sorted(candidates,key=lambda d:order.index(d['contentUrl'].split('.')[-1])):
        link=d['contentUrl'];size=int(d['contentSize'])
        fmt=link.split('.')[-1]
        dest=out/(id+'.'+fmt)
        if dest.exists() and dest.stat().st_size==size:return
        try:
            res=session.get(link,timeout=18)
            res.raise_for_status()
            if len(res.content)!=size:raise ValueError((len(res.content),size))
            dest.write_bytes(res.content)
            print(id,fmt,size,data['description'][:100],hashlib.sha256(res.content).hexdigest(),flush=True)
            return
        except Exception as e: print('Could not read',link,e,flush=True)
    raise RuntimeError(id)
if __name__=='__main__':
    for ref in sys.argv[1:] or SOUNDS:
        guard.budget(P,10)
        try:source(ref)
        except Exception as e:print(ref,repr(e),flush=True)
