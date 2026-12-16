"""Private source retrieval and recording. No accounts or external uploads."""
from pathlib import Path
import json,sys,hashlib,re,html
from urllib.request import Request,urlopen
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parents[1]))
import guard
guard.gentle()
guard.budget(D,10)
def get(url):
    return urlopen(Request(url,headers={'User-Agent':'Mozilla/5.0'}),timeout=23)
url='https://freemusicarchive.org/music/Loyalty_Freak_Music/ROLLER_DISCO_DANCE_DANCE'
body=get(url).read().decode()
releases=[json.loads(html.unescape(s)) for s in re.findall("data-track-info='([^']+)'",body)]
for i in [1,2,4,5,7,6]:
    release=releases[i-1]
    ref=release['url']
    print(i,release['title'],ref,flush=True)
    try:
        page=get(ref).read().decode()
    except Exception as ex:
        try:page=get(ref.rstrip('/')).read().decode()
        except Exception as ex2:print(ex,ex2);continue
    links=re.findall('https?://creativecommons.org/publicdomain/zero/1.0/?',page)
    if not links:
        print([i.strip() for i in page.splitlines() if 'CC0' in i or 'creativecommons.org' in i][:4]);continue
    release['licence']=links[0]
    print(links[0],flush=True)
    dst=D/f'option-{i}.mp3'
    if not dst.is_file():
        for key in ['fileUrl','downloadUrl']:
            try:
                reply=get(release[key])
                if reply.headers.get_content_type() not in ('audio/mpeg','audio/mp3','application/octet-stream'):
                    print(reply.headers.get_content_type());continue
                data=reply.read()
                if len(data)<500000:continue
                print(reply.url[:120],len(data),flush=True)
                dst.write_bytes(data)
                break
            except Exception as ex:print(ex)
    if dst.is_file():
        release['sha256']=hashlib.sha256(dst.read_bytes()).hexdigest()
    (D/f'option-{i}.json').write_text(json.dumps(release,indent=2,ensure_ascii=False),encoding='utf-8')
