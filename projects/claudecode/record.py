from source import *
from collect import cat,parse
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def index():
    rows={}
    for file in sorted(Path('music').glob('index-*.html')):
        soup=BeautifulSoup(file.read_bytes(),'html.parser')
        for el in soup.select('[data-track-info]'):
            d=json.loads(el['data-track-info'])
            rows[d['handle']]=d
    return rows

def tune(item):
    file=ROOT/'music'/(item['handle']+'.mp3')
    src=item['url']
    page=parse(src,ROOT/'music'/(item['handle']+'.html'))
    lic=[a['href'] for a in page.select('a[href]') if 'creativecommons.org' in a['href']]
    print(item['artistName'],item['title'],src,lic,flush=True)
    if not any(l.rstrip('/').endswith(('/licenses/by/4.0','/publicdomain/zero/1.0')) for l in lic):return
    page_text=page.get_text(' ',strip=True)
    pos=page_text.rfind('license')
    if pos>=0: print(page_text[pos-70:pos+28])
    for key in ['downloadUrl','fileUrl']:
        try:
            u=item[key]
            if not u:continue
            b=fetch(u,limit=20)
            if b[:5].lower().startswith(b'<') or len(b)<200000:raise ValueError((len(b),b[:30]))
            file.write_bytes(b)
            print(file.name,len(b),b[:8],flush=True)
            return
        except Exception as e:print(str(e)[:200],flush=True)

def foley():
    for k in ('Mouse click','Key strike','Space bar','Mechanical winder','Brush on wood','Short air pass','Paper movement'):
        src=cat['fx'][k]['source']
        tag=re.search('s([0-9]{4})',src)[1]
        try:
            p=parse(src,'foley/'+tag+'.html')
            urls=[]
            for e in p.find_all(['source','link','a','meta','audio']):
                for key in ['href','src','content']:
                    u=e.get(key,'')
                    if re.search(r'(?:\.wav|\.mp3|\.ogg|\.flac|creativecommons.org)',u,re.I):
                        u=urljoin(src,u)
                        if u not in urls:urls.append(u)
            text=str(p)
            print(k,tag,re.findall('(?i)CC0.{0,30}',text)[:2],urls[:5],flush=True)
            for ext in ('.wav','.mp3','.ogg'):
                found=False
                for u in urls:
                    if ext not in u or tag not in u or 'bigsoundbank.com' not in u:continue
                    try:
                        b=fetch(u,limit=8)
                        if b[:2] in (b'<!',b'<h'):continue
                        if len(b)>1000:
                            Path('foley/'+tag+ext).write_bytes(b)
                            print('ok',len(b),ext)
                            found=True
                            break
                    except Exception as e:print(str(e)[:120])
                if found:break
        except Exception as e:print(e)
    size()

if __name__=='__main__':
    rows=index()
    print('options',list(rows.keys())[:62],flush=True)
    for name in sys.argv[1:]:
        if name=='foley':foley();continue
        if name=='new':
            names=['relativity','cloud-11','unity-1','new-starts-beat','night-flow-day-grow','rockets','miami-spice']
        else:names=[name]
        for n in names:
            try:tune(rows[n])
            except Exception as exc:print(str(exc)[:200])
    size()

