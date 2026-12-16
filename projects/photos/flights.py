"""Download selected, openly licensed originals one at a time. Never modify a source photograph."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import json,re,time,requests,hashlib,html
from urllib.parse import quote

user_agent='IndependentPhotoMotionStudy/1.0 (educational motion study) python-requests/'+requests.__version__
def read_sources():
    items={}
    for index in sorted((ROOT/'refs').glob('index*.json')):
        for p in json.loads(index.read_bytes())['query']['pages'].values():
            if 'imageinfo' not in p: continue
            q={k:html.unescape(re.sub('<[^>]+>', '',str(v['value']))).strip() for k,v in p['imageinfo'][0]['extmetadata'].items()}
            title=p['title'][5:]
            if not title.lower().endswith(('.jpg','.jpeg')): continue
            if not q.get('LicenseShortName','').startswith(('CC0','CC BY ','Public')): continue
            name=title.replace(' ','_')
            h=hashlib.md5(name.encode('utf-8')).hexdigest()
            f=f'{h[0]}/{h[:2]}/{quote(name)}'
            base='https://upload.wikimedia.org/wikipedia/commons/'
            items[p['pageid']]=dict(title=title,photographer=q.get('Artist',''),license=q.get('LicenseShortName'),terms=q.get('LicenseUrl',''),taken=q.get('DateTimeOriginal',''),url='https://commons.wikimedia.org/wiki/File:'+quote(name),src=base+f,preview=base+'thumb/'+f+'/330px-'+quote(name))
    catalog={}
    for k,item in sorted(items.items(), key=lambda i:(i[1]['photographer'],i[1]['taken'])):
        if item['photographer']=='Netha Hussain' and 'from hot air balloon' in item['title']:
            key=int(re.search(r'(\d+)\.jpg',item['title'])[1])
        elif item['photographer']=='Sonse' and 'Hot-air ballooning in' in item['title']:
            key=101+len([j for j in catalog if 100<j<200])
        else:key=200+len([j for j in catalog if j>=200])
        catalog[key]=item
    return dict(sorted(catalog.items()))
    
def fetch(ids,preview=True):
    path=ROOT/('refs' if preview else 'assets')
    catalog=read_sources()
    session=requests.Session()
    session.headers.update({'User-Agent':user_agent})
    for i in ids:
        item=catalog[i]
        dest=path/f'{i:03}.jpg'
        if dest.exists():continue
        url=item['preview' if preview else 'src']
        for attempt in range(3):
            try:
                reply=session.get(url,timeout=22)
                if reply.status_code==429:
                    delay=max(12, int(reply.headers.get('Retry-After','20')))
                    print('rate limited; backing off',delay,flush=True)
                    time.sleep(delay+2)
                    continue
                reply.raise_for_status()
                if not reply.content.startswith(b'\xff\xd8'):raise ValueError('Not JPEG')
                dest.write_bytes(reply.content)
                print(i,len(reply.content),flush=True)
                break
            except Exception as e:
                print(i,e,flush=True)
                time.sleep(3)
        else:
            print('Stopped at',i,flush=True)
            return
        time.sleep(1.7)
if __name__=='__main__':
    cat=read_sources()
    if sys.argv[1]=='list':
        for k,it in cat.items():
            if k in range(101,200) or k<=86 and k%5==1 or k>=200 and 'Air' in it['title']:
                print(k,it['title'],it['taken'],it['photographer'][:22],it['license'])
    else:
        fetch(list(map(int,sys.argv[2:])),sys.argv[1]=='preview')

