"""Retrieve only first-party, public, identified sources. Assess terms before each use.
The MP3s and measurement images are private local inputs. Never ship this directory.
"""
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent))
import guard
guard.gentle()

import requests, bs4, json, hashlib, time
from urllib.parse import urlparse, parse_qs

PRESS = "https://fz1sd71lwhbqy6sh.public.blob.vercel-storage.com/press/images/"
MANUAL = "https://manual.raycast.com/"
FMA = "https://freemusicarchive.org/music/1000-handz/cc-by-free-to-use-drum-bass-instrumentals/"
INTER = "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/"
BY = "https://creativecommons.org/licenses/by/4.0"
SOURCE = ROOT/"assets"/"sources.json"


def request(url):
    for attempt in range(3):
        try:
            r = requests.get(url, timeout=14)
            r.raise_for_status()
            return r
        except requests.RequestException:
            if attempt==2:
                raise
            time.sleep(.6)


def html(url):
    return bs4.BeautifulSoup(request(url).content, "html.parser")


def save(relative,url,source,notes,fmt="",minimum=500):
    dst = ROOT/relative
    registry = json.loads(SOURCE.read_text("utf8")) if SOURCE.exists() else {}
    if not dst.exists():
        r = request(url)
        content = r.content
        if fmt:
            assert fmt in r.headers.get("Content-Type",""), (url,r.headers.get("Content-Type",""))
        assert len(content)>=minimum, (url,len(content))
        assert not content[:600].lstrip().lower().startswith((b"<!doctype html",b"<html"))
        dst.parent.mkdir(exist_ok=True,parents=True)
        dst.write_bytes(content)
    line = dict(source=source,url=url,notes=notes,size=dst.stat().st_size,sha256=hashlib.sha256(dst.read_bytes()).hexdigest())
    print(relative,line["size"],line["sha256"][:12],flush=True)
    if relative in registry:
        assert line["sha256"]==registry[relative]["sha256"], "Source revised. Recheck terms and composition."
        return
    registry[relative]=line
    SOURCE.write_text(json.dumps(registry,ensure_ascii=False,indent=2,sort_keys=True)+"\n","utf8")


def art():
    for asset in ["logo/raycast-wordmark-dark.svg","logo/raycast-logo-dark.svg",
         "mac-v2/raycast-mac-root-search-dark.png","mac-v2/raycast-mac-clipboard-history-dark.png"]:
        path = ("assets/" if asset.endswith(".svg") else "ref/")+asset.split("/")[-1]
        save(path,PRESS+asset+"?download=1","https://www.raycast.com/press","Raycast Press and Media Kit. SVGs intact. PNGs for private measurement only.")
    article = MANUAL+"snippets"
    editor = html(article).select_one('img[alt="Snippet editor in Raycast"]')
    target = parse_qs(urlparse(editor["src"]).query)["url"][0]
    save("ref/snippet."+target.split(".")[-1],target,article,"Current manual editor example for private measurement only.")
    for name in ("OFL.txt","Inter%5Bopsz,wght%5D.ttf"):
        save("assets/"+("Inter.ttf" if name.endswith("ttf") else "OFL.txt"),INTER+name,"https://github.com/google/fonts/tree/main/ofl/inter","Inter, unmodified, SIL OFL 1.1.")


def recordings(titles):
    data = html(FMA)
    rows = (json.loads(x["data-track-info"]) for x in data.select("[data-track-info]"))
    titles = {x.lower() for x in titles}
    for row in rows:
        k=row["title"].lower().replace(" ","-")
        if k not in titles:
            continue
        page = html(row["url"])
        license = [x["href"] for x in page.select("a[href]") if x["href"].rstrip("/")==BY]
        assert license and row["artistName"]=="1000 Handz" and row["fileUrl"].startswith("https://files.freemusicarchive.org/")
        print("CC BY",row["title"],row["url"],flush=True)
        save("audio/"+k+".mp3",row["fileUrl"],row["url"],row["title"]+" by 1000 Handz. "+license[0]+" . FMA track #"+str(row["id"])+". Private audition.","audio/",600000)
        titles.remove(k)
    if titles:
        raise KeyError(titles)


def foley():
    for slug,name in (("pages-that-turn-9-s2216","page"),("drumsticks-1-s1488","sticks")):
        url = "https://bigsoundbank.com/"+slug+".html"
        page = html(url)
        body = page.get_text(" ",strip=True)
        assert "CC0" in body and "Joseph SARDIN" in body and "royalty-free" in body.lower()
        player = page.select_one("source[type='audio/mpeg']")
        assert player and player["src"].startswith("/UPLOAD/mp3/")
        src = "https://bigsoundbank.com"+player["src"]
        save("audio/"+name+".mp3",src,url,page.title.string.split(" — ")[0]+" by Joseph SARDIN. CC0. https://bigsoundbank.com/licenses.html","audio/",1800)


if __name__=="__main__":
    if sys.argv[1]=="art":
        art()
    elif sys.argv[1]=="foley":
        foley()
    elif sys.argv[1]=="audition":
        recordings(sys.argv[2:])
    else:
        sys.exit("art | foley | audition master-key relativity ...")
