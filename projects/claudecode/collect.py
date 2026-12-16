from source import *
from bs4 import BeautifulSoup
from urllib.parse import urljoin

cat=readjson(STUDIO/'references/catalog.json')
def parse(url,filename):
    html=fetch(url,filename)
    soup=BeautifulSoup(html,'html.parser')
    return soup

brand={
 'product':'https://claude.com/product/claude-code',
 'docs':'https://code.claude.com/docs/en/overview',
 'cli':'https://code.claude.com/docs/en/interactive-mode',
 'how':'https://code.claude.com/docs/en/how-claude-code-works',
 'usage':'https://code.claude.com/docs/en/permissions',
 'quick':'https://code.claude.com/docs/en/quickstart',
 'brand':'https://www.anthropic.com/newsroom',
 'press':'https://www.anthropic.com/brand',
}
def official():
    imgs={}
    for key,url in brand.items():
        try:
            print(key,url,flush=True)
            soup=parse(url,ROOT/'web'/f'{key}.html')
            parts=soup.find_all(['img','source','video','link'])
            items=imgs[key]=[]
            for el in parts:
                alt=el.get('alt','')
                src=el.get('src') or (el.get('href','') if 'icon' in el.get('rel',[]) else '')
                if not src or len(src)>1000:continue
                src=urljoin(url,src)
                items.append([alt,src])
            for i,el in enumerate(soup.find_all('svg')):
                if i>80:break
                vb=el.get('viewbox','')
                if vb in ('0 0 24 24','0 0 16 16'):continue
                (ROOT/'web'/f'{key}{i}.svg').write_text(str(el).replace('viewbox','viewBox'),encoding='utf-8')
            for i,el in enumerate(soup.find_all('a')):
                if re.search(r'(?:media kit|assets|press kit|brand kit|logo)',el.get_text(' ',strip=True),re.I):
                    print(el.get_text(' ',strip=True)[:55],el.get('href','')[:200])
            print(len(items),'images',flush=True)
        except Exception as exc:print(str(exc)[:280])
    exportjson('web/sources.json',imgs)

def music_info(title):
    item=cat['music'][title]
    slug=re.sub('[^0-9a-z]+','-',title.lower()).strip('-')
    url=item['source']
    print(title,url,item['tags'],cat['rights'][item['rights']]['license'],flush=True)
    try:
        soup=parse(url,ROOT/'music'/f'{slug}.html')
    except Exception as exc:
        print(str(exc)[:230]);return
    urls=[]
    for el in soup.find_all(['a','source','audio','audio-player','meta','link']):
        for k,v in el.attrs.items():
            if isinstance(v,str) and re.search(r'(?:\.mp3|\.ogg|\.wav|creativecommons\.org|download)',v,re.I) and len(v)<1200:
                u=urljoin(url,v)
                if u not in urls:urls.append(u)
    text=str(soup)
    for u in re.findall(r'https?://[^" <>\\]+?\.mp3',text):
        if u not in urls:urls.append(u)
    print(urls[:9])
    exportjson(ROOT/'music'/f'{slug}.json',urls)
    return urls

def collection():
    names=['Sunglasses','After Party','Work','People are spinning','Old Key','Simulacra','Effervescence','Emergent','Machina']
    for name in names:
        try:music_info(name)
        except Exception as e:print(e)
    print([x for x in cat['fx']])
if __name__=='__main__':
    if 'brand' in sys.argv:official()
    if 'music' in sys.argv:collection()

