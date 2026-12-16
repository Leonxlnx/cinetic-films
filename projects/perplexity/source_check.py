"""Local verification of the cited open textbook’s UCF Pressbooks edition."""
from machine import *
import requests,hashlib,re,json
from bs4 import BeautifulSoup
URL='https://pressbooks.online.ucf.edu/osuniversityphysics3/chapter/interference-in-thin-films/'
if __name__=="__main__":
    f=P/'ref/pressbooks_page.html'
    if not f.exists():
        r=requests.get(URL,timeout=12)
        print(r.url,r.status_code,len(r.content),flush=True)
        if r.status_code!=200:sys.exit(1)
        f.write_bytes(r.content)
    d=BeautifulSoup(f.read_bytes(),'html.parser')
    text=' '.join(d.stripped_strings)
    print(d.title)
    target='The bubbles are darkest where they are thinnest.'
    print('quote present',target in text)
    for k in ('darkest','License','under a Creative Commons','William Moebs','Copyright'):
        n=text.find(k)
        if n>0:print(k,text[max(0,n-66):n+151])
    print([a['href'] for a in d.select('a[href]') if 'creativecommons' in a['href']])
