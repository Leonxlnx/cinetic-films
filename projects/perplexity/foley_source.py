"""Evidence and permitted downloads for the tailored sound palette."""
from machine import *
import requests, re, json, hashlib
from bs4 import BeautifulSoup
from urllib.parse import urljoin

SITE="https://mixkit.co/"
pages={
 "license":"license/modal/sfxFree/",
 "help":"free-sound-effects/",
 "pearls":"free-sound-effects/bubbles/",
 "drops":"free-sound-effects/water/",
 "wind":"free-sound-effects/whoosh/",
}
def url(k):return urljoin(SITE,pages[k])
def source(k):
    p=Path('ref/sfx-'+k+'.html')
    if not p.exists():
        r=requests.get(url(k),timeout=18)
        r.raise_for_status()
        p.write_bytes(r.content)
    return BeautifulSoup(p.read_bytes(),'html.parser')
def meta(k):
    d=source(k)
    if k=='license':print(' '.join(d.stripped_strings));return
    if k=='help':
        text=' '.join(d.stripped_strings)
        for q in re.findall(r'[^.]{0,80}(?:attribution|license|commercial|free to download)[^.]{0,75}',text,flags=re.I):print(q)
        return
    print(k,url(k))
    for j,h in enumerate(d.find_all('h2')):
        if j==0:print(str(h.parent.parent)[:1700])
        print(' '.join(h.stripped_strings))
if __name__=="__main__":
    for key in sys.argv[1:] or pages:
        try:meta(key)
        except Exception as e: print(type(e).__name__,e)
