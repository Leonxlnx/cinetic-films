from source import *
from bs4 import BeautifulSoup
from urllib.parse import urljoin

def laptop(name):
    src='https://commons.wikimedia.org/wiki/File:'+name+'_keyboard.ogg'
    b=fetch(src,'foley/'+name.lower()+'.html')
    p=BeautifulSoup(b,'html.parser')
    compact=p.get_text(' ',strip=True)
    loc=compact.find('Licensing')
    print(src,compact[max(0,loc-210):loc+350])
    links=[e['href'] for e in p.select('a[href]') if 'upload.wikimedia.org' in e['href'] and e['href'].endswith('.ogg')]
    if not links:
        links=[e['src'] for e in p.select('source[src]') if e['src'].endswith('.ogg')]
    print(links[:3])
    if not links or 'public domain' not in compact.lower():return
    b=fetch(urljoin(src,links[0]),'foley/'+name.lower()+'.ogg')
    print(len(b),b[:12])
if __name__=='__main__':
    for n in ('Laptop','Computer'):
        try:laptop(n)
        except Exception as e:print(e)

