from pathlib import Path
import sys,os,time
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent))
import guard
guard.gentle()
guard.budget(D,10)
for k in ['OPENCV_FOR_THREADS_NUM','NUMEXPR_MAX_THREADS','BLIS_NUM_THREADS']:
    os.environ[k]='1'
R=D/'refs'
A=D/'assets'
P=D/'proof'
M=D/'audio'
def now():
    import datetime
    return datetime.datetime.now(datetime.timezone.utc).isoformat(timespec='seconds')
def log(info):
    with open(D/'work-log.md','a',encoding='utf-8') as fp:
        fp.write(f'- {now()}  {info}\n')
def fetch(url,file=None):
    import requests
    if file is not None and file.exists():return file.read_bytes()
    response=requests.get(url,timeout=22)
    print(response.status_code, len(response.content),url[:100],flush=True)
    response.raise_for_status()
    if file:
        file.write_bytes(response.content)
        with open(R/'urls.tsv','a',encoding='utf8') as fp:fp.write(f'{now()}\t{file.relative_to(D).as_posix()}\t{url}\n')
    return response.content
def page(url=None,name=None):
    from bs4 import BeautifulSoup
    path=R/(name+'.html') if name else None
    return BeautifulSoup(fetch(url,path),'html.parser')
def parse_imgs(site):
    print('\n'.join(str((n,img.get('alt','')[:50],(img.get('src') or img.get('data-src') or '')[:180])) for n,img in enumerate(site.find_all('img'))))
