from pathlib import Path
import sys
proj=Path(__file__).resolve().parents[1]
sys.path.insert(1,str(proj.parent))
import guard
guard.gentle()
import json, hashlib, requests,re
from bs4 import BeautifulSoup
from urllib.parse import urljoin
files={
'news':'https://www.apple.com/newsroom/2026/03/apple-introduces-the-new-macbook-air-with-m5/',
'air':'https://www.apple.com/macbook-air/',
'guide':'https://support.apple.com/guide/macbook-air/take-a-tour-apd9310297b0/mac',
'but':'https://www.si.edu/object/giant-blue-morpho%3Anmnheducation_10866492',
'but2':'https://commons.wikimedia.org/wiki/File:Morpho_menelaus.png',
'but3':'https://commons.wikimedia.org/wiki/File:Morpho_menenlaus_(Menelaus_blue_morpho_butterfly)_(23472421299).jpg',
'ketsa':'https://freemusicarchive.org/music/Ketsa/cc-by-free-to-use-for-anything',
'lfm':'https://loyaltyfreakmusic.com/',
'guide2':'https://www.apple.com/macbook-air/specs/',
}
def fetch(name,url,folder='ref'):
 p=proj/folder/name
 if not p.exists():
  try:
   r=requests.get(url,timeout=18,headers={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36'})
   r.raise_for_status()
   p.write_bytes(r.content)
   (p.with_name(p.name+'.source.json')).write_text(json.dumps(dict(source=url,hash=hashlib.sha256(r.content).hexdigest(),type=r.headers.get('Content-Type'),length=len(r.content)),indent=2))
   print(name,r.status_code,len(r.content),flush=True)
  except Exception as e:
   print(name,str(e)[:220],flush=True)
   return None
 return p
def page(name,url=None):
 p=fetch(name,url or files[name]);return BeautifulSoup(p.read_bytes(),'html.parser') if p else None
if __name__=='__main__':
 for key in sys.argv[1:] or list(files):
  f=fetch(key,files[key])
  if not f: continue
  soup=page(key)
  if key=='but': print([i.get('src') for i in soup.select('img') if 'ids.si' in str(i)][:6])
  if key in ['but2','but3']: print([i.get('href') for i in soup.select('.fullImageLink a')][:2])
  if key in ['air','news','guide','guide2']: print([i.get('src') or i.get('data-empty') for i in soup.select('img')][:3], [u[:240] for u in re.findall(r'[\w:/\.\-\_]+\.usdz',f.read_text(encoding="utf-8"))][:10])
  if key=='ketsa': print(str(soup.find(lambda i:'data-track' in str(i.attrs)))[:900])

