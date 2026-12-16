from pathlib import Path
import sys,json,time,requests
from bs4 import BeautifulSoup as BS
from urllib.parse import quote
D=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(D),str(D.parent)]
import guard
guard.gentle()
from PIL import Image,ImageDraw
R=lambda path:json.loads(path.read_text('utf8')) if path.exists() else {}
C=D/'cache'/'commons'
C.mkdir(exist_ok=True)
library=C/'info.json'
seen=R(library)
files=R(D/'cache'/'options.json')
http=requests.Session()
http.headers.update({'User-Agent':'GoogleLensMotionStudy/1.0 (CC BY educational independent film; https://openai.com/) python-requests/'+requests.__version__})
def get(url,path):
 if path.exists():return path.read_bytes()
 if not url.startswith(('https://commons.wikimedia.org/','https://thumb.wikimedia.org/','https://upload.wikimedia.org/')):raise ValueError('Unexpected URL.')
 q=http.get(url,timeout=12);time.sleep(.4)
 if q.status_code==429:raise SystemExit('Rate limit, defer requests.')
 q.raise_for_status()
 path.write_bytes(q.content);return q.content
def inspect(key,name):
 page='https://commons.wikimedia.org/wiki/'+quote(name.replace(' ','_'),safe=':(),')
 doc=BS(get(page,C/f'{key}.html'),'html.parser')
 image=doc.select_one('#file img')
 author=doc.select_one('#fileinfotpl_aut').find_next_sibling('td').get_text(' ',strip=True)
 links=[a['href'] for a in doc.select('.licensetpl a[href]') if 'creativecommons.org/' in a['href']]
 license=next((url for url in links if ('/licenses/by/' in url or '/publicdomain/zero/' in url)),None)
 print(key,author[:34],license,flush=True)
 if not license:return
 direct=doc.select_one('#file a')['href'].split('?')[0];thumb=image.get('src').split('?')[0]
 seen[key]=dict(name=name,author=author,license=license if license.startswith('http') else 'https:'+license,page=page,file=direct,thumb=thumb)
 library.write_text(json.dumps(seen,ensure_ascii=False,indent=2),'utf8')
 get(thumb,C/f'{key}.jpg')
def sheet():
 keys=[key for key in seen if (C/f'{key}.jpg').exists()]
 if not keys:return
 sheet=Image.new('RGB',(960,186*((len(keys)+3)//4)))
 d=ImageDraw.Draw(sheet)
 for n,key in enumerate(keys):
  im=Image.open(C/f'{key}.jpg');w=im.size
  im.thumbnail((238,165))
  x,y=n%4*240,n//4*186
  sheet.paste(im,(x+(238-im.width)//2,y))
  d.text((x+7,y+166),key+' '+str(w))
 sheet.save(D/'cache/commons.jpg',quality=94)
if __name__=='__main__':
 for key in sys.argv[1:] or files:
  try:
   if key=='sheet':break
   if key.startswith('+'):
    k=key[1:];get(seen[k]['file'],D/'source'/f'{k}.jpg')
   else:inspect(key,files[key])
  except Exception as e:print(key,str(e)[:100],flush=True)
 sheet()

