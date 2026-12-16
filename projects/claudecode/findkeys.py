from source import *
from bs4 import BeautifulSoup
sources={
 '1726':'https://bigsoundbank.com/slow-macbook-keyboard-1-s1726.html',
 '1727':'https://bigsoundbank.com/slow-macbook-keyboard-2-s1727.html',
 '1730':'https://bigsoundbank.com/slow-imac-keyboard-s1730.html',
 '0229':'https://bigsoundbank.com/computer-keyboard-s0229.html'
}
def record(n,src):
    page=BeautifulSoup(fetch(src,'foley/'+n+'.html'),'html.parser')
    if 'CC0' not in page.get_text(' ',strip=True):raise ValueError(src)
    urls=[e.get('src') for e in page.select('source[src]') if n+'.ogg' in e.get('src')]
    if not urls:raise ValueError(src)
    b=fetch(urllib.parse.urljoin(src,urls[0]),'foley/'+n+'.ogg',limit=12)
    print(n,len(b),b[:8])
if __name__=='__main__':
    for n,src in sources.items():
        try:record(n,src)
        except Exception as e:print(e)

