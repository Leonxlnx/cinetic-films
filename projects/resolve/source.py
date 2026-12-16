import sys
from pathlib import Path
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
import guard
guard.gentle()
import requests, re, json, concurrent.futures
from bs4 import BeautifulSoup
REF=R/'ref'
pages={
 'lava':'https://www.usgs.gov/media/videos/january-22-2025-kilauea-episode-5-lava-fountain-high-resolution-video',
 'finder':'https://creatorchords.com/music/find-them/',
 'discover':'https://creatorchords.com/music/discovery/',
 'hyper':'https://www.scottbuckley.com.au/library/hyperion/',
 **{p:'https://www.blackmagicdesign.com/products/davinciresolve/'+p+'/' for p in ['edit','color','fusion','fairlight']},
 'resolve':'https://www.blackmagicdesign.com/products/davinciresolve/'
}
def get(src,dst,limit=75):
 target=R/dst
 if target.exists():return target
 with requests.get(src,stream=True, timeout=30) as resp:
  resp.raise_for_status()
  if int(resp.headers.get("Content-Length",0)) > 2**20*limit: raise ValueError(f'File over {limit} MiB {src}')
  tmp=target.with_suffix('.tmp')
  with tmp.open('wb') as out:
   for chunk in resp.iter_content(2**16):
    out.write(chunk)
    if out.tell()>limit*2**20:raise ValueError(src)
  tmp.replace(target)
 return target
def soup(key):return BeautifulSoup((REF/(key+'.html')).read_bytes(),'html.parser')
def read(key):
 try:
  file=get(pages[key],REF/(key+'.html'))
  src=file.read_text('utf-8')
  audio=set(re.findall(r'https?://[^\s"<>]{3,195}?\.mp[34]',src.replace('\\/','/')))
  print(key,file.stat().st_size, sorted(audio)[:4],flush=True)
 except Exception as e:print(key,str(e))
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(read,sys.argv[1:] or list(pages)))
