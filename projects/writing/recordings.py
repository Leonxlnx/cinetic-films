from inputs import *
from urllib.parse import urljoin
library={
    'mouse':'apple-magic-mouse-single-click-s1742',
    'click':'pen-click-s0613',
    'cap':'pen-cap-s0054',
    'clap':'clapperboard-s1011',
    'lead':'pencil-2-s3233',
    'write':'pencil-signature-1-s3236',
    'news':'news-paper-pages-s1250',
    'turn':'turned-page-s0164',
    'fold':'newspaper-page-s0669',
    'scrape':'paper-s0785',
    'tear':'torn-paper-8-s3245'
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



