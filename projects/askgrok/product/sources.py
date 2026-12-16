"""Resolve the cited colors of first-party product UI for private reference."""
import sys,json,re,hashlib
from pathlib import Path
from urllib.parse import urljoin
from concurrent.futures import ThreadPoolExecutor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parents[1]))
import guard
guard.gentle()
import requests
from bs4 import BeautifulSoup
REF=P.parent/'references'

def styles(site):
    name,url=site
    loc=P/(name+'.css')
    if not loc.exists():
        r=requests.get(url,timeout=4)
        if r.ok:loc.write_bytes(r.content)
        else:return None
    content=loc.read_text(encoding='utf-8')
    if 'grok-bot-mark__head' in content:
        for cls in ['grok-bot-mark__head','grok-bot-mark__eye','marketplace-bot-mark--flat','share-template-mark']:
            for m in re.finditer(cls+r'[^{]{0,80}\{[^}]{0,220}\}',content):
                print(name,m.group()[:240],flush=True)
    colors=re.findall(r'#[\da-fA-F]{6}',content)
    return dict(name=name,url=url,hash=hashlib.sha256(loc.read_bytes()).hexdigest(),colors=sorted(set(x.upper() for x in colors)))

def apply(site):
    try:return styles(site)
    except requests.RequestException:return None

def main():
    guard.budget(P.parent,10)
    pages=(('slackkit','https://slack.com/media-kit'),('bot','https://grok.com/product/bot'))
    css=[]
    for page,address in pages:
        doc=BeautifulSoup((REF/(page+'.html')).read_bytes(),'html.parser')
        for i,link in enumerate(doc.select('link[rel="stylesheet"]')):
            if page=='slackkit' and i>1:break
            css.append((page+str(i),urljoin(address,link['href'])))
    with ThreadPoolExecutor(max_workers=3) as pool:
        out=[d for d in pool.map(apply,css) if d]
    (P/'source-colors.json').write_text(json.dumps(out,indent=2),encoding='utf-8')
    print('Retrieved',len(out),'of',len(css),'stylesheets.')
    for d in out:
        if 'slack' in d['name']:
            print(d['name'],','.join(c for c in d['colors'] if c in [
              '#E01E5A','#ECB22E','#36C5F0','#2EB67D','#4A154B','#611F69','#1D1C1D','#616061',
              '#007A5A','#1264A3','#FCF4E8','#E8F5FA','#FFFFFF','#000000']))
if __name__=='__main__':main()
