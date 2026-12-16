"""Collect only previously identified public, credited assets for this local edit."""
import sys, json, hashlib, re
from pathlib import Path
from urllib.parse import parse_qs,urlsplit,urljoin
F=Path(__file__).resolve().parent
sys.path.insert(0,str(F.parent))
import guard
guard.gentle()
import requests
from bs4 import BeautifulSoup

def get(url):
    r=requests.get(url,timeout=22)
    r.raise_for_status()
    return r.content

def fma(slug):
    url='https://freemusicarchive.org/music/beat-mekanik/single/'+slug+'/'
    soup=BeautifulSoup(get(url),'html.parser')
    track=json.loads(soup.select_one('[data-track-info]')['data-track-info'])
    track['license']=soup.select_one('[rel=license]')['href']
    if track['license'].rstrip('/')!='https://creativecommons.org/licenses/by/4.0':
        raise ValueError(track['license'])
    track['info']=' '.join(soup.get_text().split()).split('Track info')[-1].split('Sign in to comment')[0]
    print(track['title'],track['license'],track['info'][:360],flush=True)
    p=F/'music'/f'{slug}.mp3'
    if not p.exists():
        data=get(track['fileUrl'])
        if data[:3]!=b'ID3' and data[0]!=255:raise ValueError((len(data),data[:60]))
        p.write_bytes(data)
    track['sha256']=hashlib.sha256(p.read_bytes()).hexdigest()
    p.with_suffix('.json').write_text(json.dumps(track,indent=2))

def visual(section,include):
    url='https://v0.app/docs/'+section
    html=get(url)
    soup=BeautifulSoup(html,'html.parser')
    for k,i in enumerate(soup.select('img')):
        raw=i['src']
        src=parse_qs(urlsplit(raw).query).get('url',[urljoin(url,raw)])[0]
        if not i.get('alt',''): continue
        print(section,k,i['alt'],src,flush=True)
        p=F/'refs'/f'{section}-{k}.png'
        if k in include and not p.exists():
            p.write_bytes(get(src))
            p.with_suffix('.txt').write_text(src)

def fontfiles():
    from fontTools.ttLib import TTFont
    from fontTools.varLib.instancer import instantiateVariableFont
    a=F/'assets'
    base='https://raw.githubusercontent.com/google/fonts/main/ofl/geist/'
    for fn,src in (('Geist.ttf','Geist%5Bwght%5D.ttf'),('OFL.txt','OFL.txt')):
        if not (a/fn).exists():(a/fn).write_bytes(get(base+src))
    for weight in (400,450,500,550):
        fixed=instantiateVariableFont(TTFont(a/'Geist.ttf'),{'wght':weight},inplace=True)
        fixed.save(a/f'g{weight}.ttf')
    logo=BeautifulSoup(get('https://v0.app/'),'html.parser').select_one('svg[viewbox="0 0 147 70"]')
    d=[p['d'] for p in logo.select('path')]
    assert len(d)==2
    (a/'v0.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="147" height="70" viewBox="0 0 147 70">'+''.join(f'<path d="{path}"/>' for path in d)+'</svg>')

def foley():
    slugs=['macbook-trackpad-simple-click-s1740','quick-imac-keyboard-s1731',
           'drops-of-water-1-s1384','splash-small-4-s1532','miscanthus-sinensis-6-s1816',
           'miscanthus-sinensis-2-s1812','common-nightingale-3-s3088']
    for slug in slugs:
        p=F/'music'/(slug[-4:]+'.mp3')
        if p.exists():continue
        url='https://bigsoundbank.com/'+slug+'.html'
        soup=BeautifulSoup(get(url),'html.parser')
        if 'CC0 (public domain)' not in soup.get_text():raise ValueError(slug)
        item=[json.loads(i.get_text()) for i in soup.select('script[type="application/ld+json"]') if 'AudioObject' in i.get_text()][0]
        src=urljoin(url,soup.select_one('audio source')['src'])
        audio=get(src)
        if audio[:3]!=b'ID3' and audio[0]!=255:raise ValueError((len(audio),audio[:60]))
        p.write_bytes(audio)
        item['source']=src
        item['sha256']=hashlib.sha256(audio).hexdigest()
        p.with_suffix('.json').write_text(json.dumps(item,indent=2))
        print(slug,item.get('author'),item.get('creator'),len(audio),flush=True)

if __name__=='__main__':
    for arg in sys.argv[1:]:
        try:
            if arg=='type':
                fontfiles()
            elif arg=='fx':
                foley()
            elif arg.startswith('docs/'):
                data=arg[5:].split(',')
                visual(data[0],set(map(int,data[1:])))
            else:fma(arg)
        except Exception as e:print(arg,repr(e),flush=True)
