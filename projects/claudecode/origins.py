from source import *
from collect import parse,cat
from urllib.parse import urljoin

def typography():
    for item in ['geist/Geist[wght].ttf','geistmono/GeistMono[wght].ttf','inter/Inter[opsz,wght].ttf','ibmplexmono/IBMPlexMono-Regular.ttf','ibmplexmono/IBMPlexMono-Medium.ttf']:
        branch,name=item.split('/')
        try:
            for fn in [name,'OFL.txt']:
                u='https://raw.githubusercontent.com/google/fonts/main/ofl/'+branch+'/'+urllib.parse.quote(fn)
                out=ROOT/'art'/((branch+'-' if fn[0]=='O' else '')+fn.replace('[wght]','').replace('[opsz,wght]','').lower())
                data=fetch(u,out)
                print(out.name,len(data),data[:8],flush=True)
        except Exception as e:print(e)

def inspect():
    imgs=readjson(ROOT/'web/sources.json')
    for key,refs in imgs.items():
        for i,(alt,src) in enumerate(refs):
            if re.search(r'(?:terminal|cli |permission|prompt|screen|\.ico|favicon|claude.+\.svg|claude code)',alt+' '+src,re.I):
                print(key,i,alt[:62],src[:185])
    files=[f for f in (ROOT/'web').glob('product*.svg')]
    for f in sorted(files)[:22]:
        s=f.read_text(encoding='utf-8')
        print(f.name,len(s),s[:110])
    try:
        s=parse('https://www.anthropic.com/news','web/news.html')
        for el in s.find_all('a'):
            if 'press kit' in el.get_text(' ',strip=True).lower(): print('press kit',el.get('href'))
    except Exception as e:print(e)

def source_assets():
    imgs=readjson(ROOT/'web/sources.json')
    taken=set()
    for key,refs in imgs.items():
        if key not in ('product','how','docs','usage'):continue
        for i,(alt,src) in enumerate(refs):
            if src in taken:continue
            label=(alt+' '+src).lower()
            if ('terminal' in label or 'favicon' in label or (key=='usage' and 'permission' in label) or ('claude' in alt.lower() and '.svg' in label)):
                try:
                    suffix=Path(urllib.parse.urlsplit(src).path).suffix
                    if suffix not in ('.png','.webp','.avif','.jpg','.svg','.ico'):continue
                    target=ROOT/'web'/f'{key}-{i}{suffix}'
                    b=fetch(src,target,16,4)
                    print(target.name,len(b),b[:12])
                    taken.add(src)
                except Exception as e:print(str(e)[:160])

def select():
    urls=[]
    for name in sorted((ROOT/'music').glob('*.json')):
        picks=readjson(name)
        for u in picks:
            if '.mp3' in u and 'scottbuckley.com.au' in u:
                urls.append([name.stem,u])
                break
    for slug,u in urls:
        try:
            print(slug,u,flush=True)
            data=fetch(u,ROOT/'music'/f'{slug}.mp3',timeout=40)
            print(len(data),data[:10])
        except Exception as exc:print(str(exc)[:220])
    # Artist pages and CC0 or CC BY sources only
    for slug,url in [
        ('robot','https://loyaltyfreakmusic.com/music/robot-dance/'),
        ('robot-fma','https://freemusicarchive.org/music/Loyalty_Freak_Music/Robot_Dance/'),
        ('handz','https://freemusicarchive.org/music/1000-handz/cc-by-free-to-use-drum-bass-instrumentals/'),
        ('ketsa','https://freemusicarchive.org/music/Ketsa/cc-by-free-to-use-for-anything/'),
        ('grumple','https://freemusicarchive.org/music/grumplefunk/'),
        ('mechanik','https://freemusicarchive.org/music/beat-mekanik/'),
    ]:
        try:
            soup=parse(url,ROOT/'music'/f'index-{slug}.html')
            tracks=soup.find_all(lambda t:'data-track' in t.attrs)
            print(slug,len(tracks),flush=True)
            if tracks:
                el=tracks[0]
                print(str(el.get('data-track'))[:620])
                exportjson(ROOT/'music'/f'tracks-{slug}.json',[json.loads(t.get('data-track')) for t in tracks])
            else:
                print([t.get('href')[:110] for t in soup.find_all('a') if t.get('href') and ('music/' in t.get('href') or 'archive.org' in t.get('href'))][:9])
        except Exception as exc:print(str(exc)[:160])
    
if __name__=='__main__':
    for op in sys.argv[1:]:
        {'inspect':inspect,'fonts':typography,'brand':source_assets,'music':select}[op]()

