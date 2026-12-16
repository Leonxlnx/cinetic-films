"""Cache only approved sound files from each public download button.

Mixkit's Sound Effects Free License permits synchronization and alteration
in the film and expressly prohibits repackaging the raw audio with source
files. This is a private local cache in ref/ and may be rebuilt independently.
"""
from machine import *
from foley_source import source,url,SITE
from urllib.parse import urljoin
from bs4 import BeautifulSoup
import hashlib,json,requests

LABELS={
 'soap': ('pearls',2925,'Soap bubble sound'),
 'drop': ('pearls',1317,'Water bubble'),
 'liq':  ('pearls',3000,'Liquid bubble'),
 'deep': ('pearls',1321,'Deep water bubbles'),
 'cave': ('drops',3179,'Water drop splashes in cave'),
 'sink': ('drops',1879,'Bathroom sink water drip'),
 'air':  ('wind',1489,'Air woosh'),
}
BASE=P/'ref'/'cache'
def load_file(k):
    return BASE/(k+'.wav')
def download(k):
    page,i,title=LABELS[k]
    item=str(i)
    body=source(page)
    e=body.find(attrs={'data-audio-player-item-id-value':item})
    assert e, (page,i,title)
    card=e.find_parent(class_='item-grid-card')
    assert card.find('h2').get_text().strip()==title
    dl=card.find(attrs={'data-download--button-modal-url-value':True})
    link=urljoin(SITE,dl.get('data-download--button-modal-url-value'))
    button=BASE/(k+'.html')
    if not button.exists():
        r=requests.get(link,timeout=18)
        r.raise_for_status()
        button.write_bytes(r.content)
    modal=BeautifulSoup(button.read_bytes(),'html.parser')
    loc=modal.find(attrs={'data-download--modal-url-value':True})
    assert loc
    wav=loc.get('data-download--modal-url-value')
    assert wav.startswith("https://assets.mixkit.co/") and wav.endswith('.wav')
    target=load_file(k)
    if not target.exists():
        r=requests.get(wav,timeout=28)
        r.raise_for_status()
        if r.content[:4] not in [b"RIFF",b"RF64"]:raise RuntimeError('No WAV at public link')
        target.write_bytes(r.content)
    digest=hashlib.sha256(target.read_bytes()).hexdigest()
    info=dict(short=k,id=i,title=title,homepage=url(page),terms=url('license'),public_button=link,wave=wav,sha256=digest)
    (BASE/(k+'.json')).write_text(json.dumps(info,indent=2))
    print(k,title,round(target.stat().st_size/1048576,2),'MiB',flush=True)
if __name__=="__main__":
    BASE.mkdir(exist_ok=True)
    licenseText=' '.join(source('license').stripped_strings)
    assert 'commercial and non-commercial' in licenseText and 'modify' in licenseText
    for target,sourcefile in [('drops','water'),('wind','whoosh')]:
        p=Path('ref/sfx-'+target+'.html')
        q=Path('ref/sfx-'+sourcefile+'.html')
        if q.exists() and not p.exists():p.write_bytes(q.read_bytes())
    for q in sys.argv[1:] or LABELS:
        try:download(q)
        except Exception as e:print(q,type(e).__name__,e,flush=True)
