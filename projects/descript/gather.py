"""Reference and rights research, private only. The offline render does not fetch files."""
from pathlib import Path
import sys
ROOT=Path(__file__).parent.resolve()
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()
import requests, re, json,hashlib
from bs4 import BeautifulSoup
R=ROOT/'research'
S=ROOT/'sources'

def fetch(url, dest, force=False):
    guard.budget(ROOT,10)
    if isinstance(dest,str):dest=R/dest
    if not dest.exists() or force:
        response=requests.get(url,timeout=(7,24))
        response.raise_for_status()
        assert len(response.content)>100
        dest.write_bytes(response.content)
        with (R/'log.jsonl').open('a', encoding='utf-8') as fp:
            fp.write(json.dumps({'request':url,'resolved':response.url,'path':dest.relative_to(ROOT).as_posix(),'sha256':hashlib.sha256(response.content).hexdigest()})+'\n')
    print(dest.name,dest.stat().st_size,flush=True)
    return dest.read_bytes()

def soup(path):
    if isinstance(path,str):path=R/path
    return BeautifulSoup(path.read_text('utf-8'),'html.parser')

def page(url,name):
    fetch(url,name+'.html')
    return soup(name+'.html')

def take(who,n,s=''):
    p=page(f'https://freesound.org/people/{who}/sounds/{n}/',f'fs{n}')
    for link in p.find_all('a',href=lambda s:s and 'creativecommons.org' in s):print(link.text.strip(),link['href'])
    print(re.findall(r'https://[^"\s<>]+?hq\.mp3',str(p))[:2])

if __name__=='__main__':
    for op in [
        lambda:take('davidbain',135648),
        lambda:page('https://www.descript.com/','brand'),
        lambda:page('https://www.descript.com/video-editing','video'),
        lambda:page('https://freemusicarchive.org/music/Ketsa/cc-by-free-to-use-for-anything/','cc-by')]:
        try:op()
        except Exception as e:print(e,flush=True)
