"""Private first-party reference and asset collection. Downloaded assets are kept separate."""
from common import *
from urllib.parse import urljoin
import hashlib,requests,time,re
from bs4 import BeautifulSoup
S=requests.Session()
UA="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/133.0.0.0 Safari/537.36"
S.headers['User-Agent']=UA
urls={'brand':'https://cursor.com/en-US/brand','agent':'https://cursor.com/blog/agent-best-practices',
      'tab':'https://cursor.com/en-US/tab','home':'https://cursor.com/home','design':'https://cursor.com/blog/design-mode',
      'editor':'https://cursor.com/editor','index':'https://cursor.com','doc':'https://cursor.com/docs/llms.txt',
      'browser':'https://cursor.com/docs/agent/browser','tabdocs':'https://cursor.com/docs/tab/overview'}
def grab(url,target,limit=40000000):
    p=Path(target)
    if p.is_file():return p
    if not url.startswith('https://'): raise ValueError(url)
    r=S.get(url,timeout=(6,17),stream=True)
    r.raise_for_status()
    size=0
    data=[]
    for chunk in r.iter_content(65536):
        size+=len(chunk)
        if size>limit:raise ValueError('Asset too large',size)
        data.append(chunk)
    val=b''.join(data)
    if not val:raise ValueError('Empty file')
    if p.suffix.lower() in ('.wav','.mp3','.jpeg','.png','.jpg','.ttf','.zip') and b'html' in val[:60]:raise ValueError('HTML response')
    p.parent.mkdir(parents=True,exist_ok=True)
    p.write_bytes(val)
    entry={'utc':now(),'source':url,'path':p.as_posix(),'bytes':size,'sha256':hashlib.sha256(val).hexdigest()}
    with open('refs/downloads.jsonl','a',encoding='utf-8') as f:f.write(json.dumps(entry)+'\n')
    print(now(),p,size,flush=True)
    return p
def page(id):
    u=urls.get(id,'https://freemusicarchive.org/music/grumplefunk/single/'+id+'/')
    p=grab(u,f'refs/{id}.html')
    return BeautifulSoup(read(p),'html.parser')
def show(id):
    doc=page(id)
    print(id,str(doc.title)[:130])
    if id in urls:
        for i in doc.select('a[href]'):
            href=i['href']
            if '.zip' in href:print('bundle',href)
        for i in doc.select('video,video source'):
            print('Source',str(i.attrs)[:340])
        for i in doc.select('img')[:7]:
            print('Image',i.get('alt',''),i.get('src','')[:122])
    else:
        for i in doc.select('[data-track-info]')[:2]:
            d=json.loads(i['data-track-info'])
            print(str(d)[:380])
            save(f'refs/{id}.json',d)
        for i in doc.select('a[href]'):
            if 'creativecommons' in i['href']:print(i['href'])
if __name__=="__main__":
    for id in sys.argv[1:]:
        try:show(id)
        except Exception as e:print(id,str(e)[:280])
