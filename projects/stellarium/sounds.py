from inputs import *
from urllib.parse import urljoin
library={
'clock':'clock-s0007','winder':'winder-7-s2668','tube':'whoosh-7-s1800','wash':'whoosh-8-s1801',
'cine':'8mm-projector-2-s2824','slide':'slide-projector-2-s2964','key':'typewriter-key-s2842','space':'typewriter-space-s2843',
'traffic':'street-and-roads-s0608','flyby':'parisian-ring-road-tunnel-s1078'
}
def source(name):
    rel=library[name]
    url='https://bigsoundbank.com/'+rel+'.html'
    h=html(name,url)
    links=[urljoin(url,item.attrs['src']) for item in h.find_all('source',src=True) if '.mp3' in item.attrs['src']]
    body=h.get_text(' ',strip=True)
    if 'CC0' not in body:raise ValueError(name)
    print(name,links[:1],body[:75],flush=True)
    return get(S/(name+'.mp3'),links[0],url,'CC0')
if __name__=='__main__':
    for name in sys.argv[1:] or library.keys():
        try:source(name)
        except Exception as e:print(e)

