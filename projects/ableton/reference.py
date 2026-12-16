"""Download reference-only stills from the Ableton Live 13 announcement and beta notes.
These inputs aren't distributed with the project. The film draws the interface from vectors.
"""
from pathlib import Path
import io,requests,zipfile,hashlib,json
from bs4 import BeautifulSoup
ROOT=Path(__file__).parent
REFS=ROOT/'refs'
NOTES='https://www.ableton.com/en/release-notes/live-13-beta/'
PRESS='https://cdn-resources.ableton.com/resources/press/press-releases/ableton_live13_press_kit_en.zip'

class RangeReader:
    def __init__(self,url):
        self.url=url
        self.length=int(requests.head(url,timeout=10).headers['Content-Length'])
        self.position=0
    def tell(self):
        return self.position
    def seekable(self):
        return True
    def seek(self,offset,whence=0):
        self.position=[0,self.position,self.length][whence]+offset
        return self.position
    def read(self,n=-1):
        stop=self.length if n<0 else min(self.position+n,self.length)
        if self.position>=stop:return b''
        with requests.get(self.url,headers={'Range':f'bytes={self.position}-{stop-1}'},stream=True,timeout=20) as r:
            if r.status_code!=206: raise RuntimeError('No byte-range support at this URL.')
            content=r.content
        self.position=stop
        return content

def source_images():
    REFS.mkdir(exist_ok=True)
    links={}
    def write(name,url,loader=None):
        fn=REFS/name
        if not fn.exists():
            if loader: data=loader()
            else:
                r=requests.get(url,timeout=20)
                r.raise_for_status()
                data=r.content
            fn.write_bytes(data)
        links[name]={'url':url,'sha256':hashlib.sha256(fn.read_bytes()).hexdigest()}
    write('beta.html',NOTES)
    soup=BeautifulSoup((REFS/'beta.html').read_bytes(),'html.parser')
    for img in soup.select('img[src]'):
        src=img['src']
        if 'step_sequencer' in src or 'drum_synth' in src:
            write(src.split('/')[-1],src)
    logo=soup.select_one('svg[aria-label="Logo Ableton"]')
    raw=str(logo).replace('viewbox=','viewBox=')
    if logo is None:raise RuntimeError('Inspect the official navigation for the current logo.')
    if not (REFS/'mark.svg').exists():
        (REFS/'mark.svg').write_bytes(raw.encode('utf8'))
    write('mark.svg',NOTES)
    if not (REFS/'press.jpg').exists():
        with zipfile.ZipFile(RangeReader(PRESS)) as z:
            fn=next(i for i in z.namelist() if 'RGB 72 ppi' in i and 'Step Sequencer' in i and not i.startswith('__MACOSX'))
            write('press.jpg',PRESS,lambda:z.read(fn))
    else:write('press.jpg',PRESS)
    # Keep the original receipt intact if the beta article or press files change.
    output=ROOT/'cache'/'references-observed.json'
    output.parent.mkdir(exist_ok=True)
    output.write_text(json.dumps(links,indent=2),encoding='utf8')
    expected=json.loads((ROOT/'reference.json').read_text(encoding='utf8'))
    changed=[k for k in sorted(set(links)|set(expected)) if expected.get(k)!=links.get(k)]
    print('Changed since original capture',changed)
if __name__=='__main__':source_images()
