"""Download selected CC0 field sounds through the recordist's published WAV links."""
from evidence import *
import re
BANK='https://bigsoundbank.com/'
FOLDER=P/'sources/field'
SELECTION={
    'trackpad':'macbook-trackpad-simple-click-s1740',
    'touch':'macbook-pro-trackpad-single-click-s1738',
    'mouse':'raspberry-mouse-single-click-s1735',
    'magic':'apple-magic-mouse-single-click-s1742',
    'imac':'quick-imac-keyboard-s1731',
}

def receive(key):
    url=BANK+SELECTION[key]+'.html'
    doc=source(url,key)
    if not doc:raise ValueError('No source page')
    cite=doc.get_text(' ',strip=True)
    assert 'CC0' in cite and 'SARDIN' in cite.upper()
    listing=(REF/(key+'.html')).read_text(encoding='utf-8')
    match=re.search(r'https://bigsoundbank\.com/UPLOAD/bwf-en/[0-9]+\.wav',listing)
    if not match:raise ValueError('No direct WAV published')
    wav=match.group(0)
    out=FOLDER/(key+'.wav')
    if not out.exists():
        r=requests.get(wav,timeout=24)
        r.raise_for_status()
        assert r.content[:4] in (b'RIFF',b'RF64')
        out.write_bytes(r.content)
    text=dict(title=doc.find('h1').get_text(' ',strip=True),page=url,download=wav,
              author='Joseph Sardin',license='CC0 1.0',
              sha256=hashlib.sha256(out.read_bytes()).hexdigest())
    out.with_suffix('.json').write_text(json.dumps(text,ensure_ascii=False,indent=2),encoding='utf-8')
    print(key,text['title'],out.stat().st_size,flush=True)
if __name__=='__main__':
    guard.budget(P,10)
    FOLDER.mkdir(exist_ok=True,parents=True)
    for k in sys.argv[1:]:
        try:receive(k)
        except Exception as exc:print(k,str(exc)[:170],flush=True)
