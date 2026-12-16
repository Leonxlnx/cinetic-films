"""Retrieve only recordings identified as Creative Commons Attribution by their distributor."""
from pathlib import Path
import sys, os, re, json, concurrent.futures
from urllib.parse import urljoin
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P.parent))
import guard
guard.gentle()
guard.budget(P,10)
os.chdir(P)
import requests
from bs4 import BeautifulSoup
FMA="https://freemusicarchive.org/music/"
SOU=FMA+"Soularflair/cc-by-free-to-use-for-anything-1/"
FSM="https://www.free-stock-music.com/"
SS="https://www.silvermansound.com/free-music/"
links={
    "kiss":SOU+"kissing-glass-collab-with-ketsa-glitchy-dance-electronica/",
    "city":FSM+"helkimer-city-bounce.html",
    "higher":SS+"higher-up",
    "tidie":SS+"tidie-fridie",
    "jouhatsu":SOU+"jouhatsu-electronica-glitch-deep-moody/",
    "stellar":FMA+"aurosonmusic/single/future-bass-stellar-echo/",
    "polaris":FMA+"aurosonmusic/single/future-bass-polaris-sky/",
    "looking":SS+"lookin-up",
}
def download(name):
    u=links[name]
    page=Path("ref")/(name+".html")
    if not page.exists():
        r=requests.get(u,timeout=15)
        r.raise_for_status()
        page.write_bytes(r.content)
    markup=page.read_text(encoding="utf-8").replace("\\/","/")
    b=BeautifulSoup(markup,"html.parser")
    lic=sorted(set(re.findall(r'(?:https?://)?creativecommons.org/licenses/([\w.-]+/[\w.]+)',markup)))
    link=re.search(r'''(?:fileUrl":"|href="|href='|src='|src="|url":")([^"'<>]+?\.mp3)''',markup)
    print(name,lic,link[1] if link else "no link",flush=True)
    if not (link and any(z.startswith('by/') for z in lic) and len(lic)==1):
        return
    mp3=urljoin(u,link[1])
    path=Path('sounds')/(name+".mp3")
    if not path.exists():
        a=requests.get(mp3,timeout=25)
        a.raise_for_status()
        assert a.content[:4] not in [b"<!DO",b"<htm"]
        path.write_bytes(a.content)
    print(name,path.stat().st_size,"bytes",flush=True)
    (Path("ref")/(name+".json")).write_text(json.dumps({"url":u,"track":mp3,"license":lic},indent=2))
if __name__=="__main__":
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        for fut in [pool.submit(download,n) for n in sys.argv[1:] or links]:
            try:fut.result()
            except Exception as e: print(e)
