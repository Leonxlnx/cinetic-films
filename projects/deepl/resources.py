from pathlib import Path
import sys
R=Path(__file__).resolve().parent
sys.path.insert(0,str(R.parent))
import guard
guard.gentle()
import requests, re, time, csv, hashlib, io, zipfile, json
from bs4 import BeautifulSoup
from urllib.parse import urljoin,urlparse
s=requests.Session()
def get(link,store=None,limit=28,timeout=22):
 if store and (R/store).exists():return (R/store).read_bytes()
 p=s.get(link,stream=True,timeout=timeout)
 p.raise_for_status()
 if float(p.headers.get("Content-Length",1))>limit*1e6:raise IOError((link,p.headers['Content-Length']))
 b=io.BytesIO()
 for c in p.iter_content(32768):
  b.write(c)
  if b.tell()>limit*1e6:raise IOError((link,p.headers.get('Content-Length')))
 data=b.getvalue()
 if store:
  (R/store).write_bytes(data)
  with (R/'ref'/'receipts.tsv').open('a',encoding='utf-8',newline='') as f:
   csv.writer(f,delimiter='\t').writerow([time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),store,hashlib.sha256(data).hexdigest(),len(data),link,p.url])
 return data
def page(url,k,cache=True):
 return BeautifulSoup(get(url,('ref/'+k+'.html') if cache else None),'html.parser')
def song(slug):
 url='https://www.scottbuckley.com.au/library/'+slug+'/'
 p=page(url,slug)
 a=[urljoin(url,l.get('href') or l.get('src') or '') for l in p.select('[href*=".mp3"],[src*=".mp3"]')]
 print(slug,a[:1],flush=True)
 if a:
  file='sound/'+slug+'.mp3'
  data=get(a[0],file)
  print(len(data),data[:10],flush=True)
def brand():
 for k,url in [
  ('press','https://www.deepl.com/en/press'),
  ('translate','https://www.deepl.com/en/translator'),
  ('formality','https://support.deepl.com/hc/en-us/articles/4406432804498-Use-the-formality-feature'),
  ('forms','https://support.deepl.com/hc/en-us/articles/4406432463762-About-the-formality-feature'),
  ('alts','https://support.deepl.com/hc/en-us/articles/4407359201938-Select-alternatives'),
  ('academy','https://www.deepl.com/en/academy/deepl-translator-getting-started')
 ]:
  try:
   p=page(url,k)
   print(k,p.title.get_text() if p.title else '-',flush=True)
   if k=='press':print([(a.get_text(),a.get('href')) for a in p.select("a[href]") if 'download' in a.get_text().lower()],flush=True)
   if k in ('forms','formality','alts'):print([(a.get('alt'),a.get('src')) for a in p.select('article img')][:10],flush=True)
   if k=='academy':print(str(p.find("video"))[:500],flush=True)
  except Exception as e:print(k,str(e)[:200],flush=True)
if __name__=='__main__':
 for slug in sys.argv[1:]:
  try:
   if slug=='brand':brand()
   else:song(slug)
  except Exception as e:print(e,flush=True)


