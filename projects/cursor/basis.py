"""Keep first-party silhouettes exactly as supplied. Collect small design references."""
from fetch import *
import zipfile
from urllib.parse import unquote
def inspect():
    with zipfile.ZipFile("refs/brand.zip") as z:
        for x in z.namelist():
            if x.endswith('.svg') and x.startswith('General Logos/') and ('2D_' in x or 'WORDMARK' in x):
                target=P/'assets'/Path(x).name
                target.write_bytes(z.read(x))
                print(target.name,read(target)[:118],list(set(re.findall('#[A-Fa-f0-9]{6}',read(target)))))
    for id in ('tab','agent','index','design'):
        src=read(f'refs/{id}.html')
        print(id)
        print([i[:135] for i in re.findall(r'[^"< >]+\.woff2',src)[:5]])
        print(re.findall(r'.{0,7}?(?:playbackId).{0,100}',src)[:6])
        print([(i['href']) for i in page(id).select('link[rel=stylesheet]')[:2]])
        print([(i.get('alt',''),unquote(i.get('src',''))[:168]) for i in page(id).select('img') if 'avatar' not in i.get('src','')][:3])
    paths={'onest':'https://raw.githubusercontent.com/google/fonts/main/ofl/onest/Onest%5Bwght%5D.ttf',
           'ibm':'https://raw.githubusercontent.com/google/fonts/main/ofl/ibmplexmono/IBMPlexMono-Regular.ttf',
           'inter':'https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf',
           'geist':'https://raw.githubusercontent.com/google/fonts/main/ofl/geist/Geist%5Bwght%5D.ttf',
           'manrope':'https://raw.githubusercontent.com/google/fonts/main/ofl/manrope/Manrope%5Bwght%5D.ttf',
           'plus':'https://raw.githubusercontent.com/google/fonts/main/ofl/plusjakartasans/PlusJakartaSans%5Bwght%5D.ttf',
           'dmsans':'https://raw.githubusercontent.com/google/fonts/main/ofl/dmsans/DMSans%5Bopsz,wght%5D.ttf',
           'sora':'https://raw.githubusercontent.com/google/fonts/main/ofl/sora/Sora%5Bwght%5D.ttf',
           'space':'https://raw.githubusercontent.com/google/fonts/main/ofl/spacegrotesk/SpaceGrotesk%5Bwght%5D.ttf'}
    for key,u in paths.items():
        try:
            grab(u,f'assets/{key}.ttf')
            grab(u.rsplit('/',1)[0]+'/OFL.txt',f'assets/{key}-OFL.txt')
        except Exception as e: print(key,e)
    for id in ('design','agent'):
        links=re.findall('https://image.mux.com/[^/]+/thumbnail.jpg',read('refs/'+id+'.html'))
        for i,u in enumerate(links[:3]):
            for sec in ([.4,2.,4.,6.,8.5] if i==0 else [2.4]):
                try:grab(u+'?time='+str(sec)+'&width=1440',f'refs/{id}-{i}-{sec}.jpg',3100000)
                except Exception as e: print(id,i,str(e)[:90])
    # Brand UI CSS colors, semantic variables, system faces.
    for i,link in enumerate(page('tab').select('link[rel=stylesheet]')[:4]):
        try:grab(urljoin(urls['tab'],link['href']),f'refs/tab-{i}.css',3000000)
        except Exception as e:print(e)
    print(pulse())
if __name__=="__main__":inspect()
