"""Read the public overhead recordings from their CC0 release pages."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle();guard.budget(ROOT,10)
from urllib.request import Request,urlopen
import json,re,html,hashlib
sounds={
 'paper':('OwlStorm','Paper Sketchbook Page Flips 1',320148),
 'paint':('The_Sound_Side','Paint brush.wav',332572),
 'switch':('simonjsounds','clickswitch-04.wav',265183),
 'water':('vintage2005','Bubbles popping on the surface of water',459582),
}
D=ROOT/'source'
def get(url):
 with urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=25) as r:
  return r.read()
for key,(creator,title,uid) in sounds.items():
 dst=D/(key+'.mp3')
 if dst.is_file() and (D/(key+'.json')).is_file():continue
 url=f'https://freesound.org/people/{creator}/sounds/{uid}/'
 try:
  src=get(url).decode('utf-8')
  assert re.search(r'https?://creativecommons.org/publicdomain/zero/1.0',src)
  links=re.findall(r'data-static-file-url="(https://cdn\.freesound\.org/previews/\d+/'+str(uid)+r'_\d+-hq\.mp3)"',src)
  links+=re.findall(r'data-mp3="(https://cdn\.freesound\.org/previews/\d+/'+str(uid)+r'_\d+-lq\.mp3)"',src)
  assert links
  for link in links:
   try:
    data=get(link)
    assert len(data)>2000 and data[:1]!=b'<'
    dst.write_bytes(data)
    note=dict(key=key,title=title,creator=creator,url=url,file=link,license='https://creativecommons.org/publicdomain/zero/1.0/',sha256=hashlib.sha256(data).hexdigest())
    print(key,note['file'],len(data),flush=True)
    (D/(key+'.json')).write_text(json.dumps(note,indent=2),encoding='utf-8')
    break
   except Exception as ex:print(key,link,ex,flush=True)
 except Exception as ex:print(key,url,type(ex).__name__,str(ex),flush=True)
