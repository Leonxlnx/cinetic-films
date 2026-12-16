"""Verify the recording-level grant and collect a few small field recordings.

Only artists' first-party published URLs are used. Keep these WAVs in the
editable project. The deliverable contains the mixed soundtrack only.
"""
import bench as b
from pathlib import Path
from urllib.parse import urlparse
import json,re,html,sys
import requests
BASE='https://bigsoundbank.com/'
PAGES={
 "1385": "https://bigsoundbank.com/drops-of-water-2-s1385.html",
 "1534": "https://bigsoundbank.com/splash-small-6-s1534.html",
 "2213": "https://bigsoundbank.com/pages-that-turn-6-s2213.html",
 "3233": "https://bigsoundbank.com/pencil-2-s3233.html",
 "3404": "https://bigsoundbank.com/heidelberg-printing-press-1-s3404.html",
 "3407": "https://bigsoundbank.com/heidelberg-printing-press-4-s3407.html",
 "3409": "https://bigsoundbank.com/heidelberg-printing-press-6-s3409.html",
 "0363": "https://bigsoundbank.com/great-page-that-turns-1-s0363.html",
 "0221": "https://bigsoundbank.com/pencil-s0221.html",
 "0245": "https://bigsoundbank.com/water-swirls-and-flow-s0245.html"
}
def record(sess,n,limit):
 target=b.P/'sounds'
 address=PAGES[n]
 src=target/(n+'.html')
 if not src.is_file():
  reply=sess.get(address,timeout=18)
  reply.raise_for_status()
  src.write_bytes(reply.content)
 txt=src.read_text(encoding='UTF-8')
 j=json.loads(next(l for l in txt.split('\n')if '"AudioObject"'in l))
 assert j['license']==BASE+'licenses.html'
 assert 'CC0' in txt and 'public domain'in txt.lower()
 assert 'Sardin'in j['author']['name'] and j.get('isAccessibleForFree')
 media=next(x for x in j['encoding']if x['encodingFormat']=='audio/wav')
 published=media['contentUrl']
 cap=int(media['contentSize'])
 assert published.startswith(BASE)and published.endswith(n+'.wav')
 print(n,j['name'].split('—')[0],j['duration'],round(cap/1e6,2),j['description'][:91],flush=True)
 if cap>limit:return
 wav=target/f'{n}.wav'
 if not wav.is_file():
  r=sess.get(published,timeout=23)
  r.raise_for_status()
  if not r.content.startswith(b'RIFF') or len(r.content)>limit*1.05: raise ValueError('Unavailable wave')
  wav.write_bytes(r.content)
 return dict(label=j['name'].split('—')[0].strip(),page=address,source=published,
             owner=j['author']['name'],terms=j['license'],sha256=b.sha(wav))
def collect(only=None):
 folder=b.P/'sounds'
 out=folder/'origin.json'
 items=b.read(out)if out.exists() else {}
 sess=requests.Session()
 if not (folder/'license.html').exists():
  r=sess.get(BASE+'licenses.html',timeout=15)
  r.raise_for_status()
  assert 'CC0'in r.text
  (folder/'license.html').write_bytes(r.content)
 for n in (only or PAGES):
  try:
   entry=record(sess,n,8_000_000)
   if entry:
    items[n]=entry
    b.write(out,items)
  except Exception as exc:print(n,type(exc).__name__,str(exc)[:155],flush=True)
if __name__=='__main__':collect(sys.argv[1:])
