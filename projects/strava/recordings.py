"""Fetch only the six named CC0 field recordings listed in audio/sources.json."""
from pathlib import Path
import re, json,requests
from bs4 import BeautifulSoup
import hashlib,subprocess
ROOT=Path(__file__).resolve().parent
AUDIO=ROOT/'audio'
PAGES=json.loads((AUDIO/'sources.json').read_text('utf8'))
def take(key,page):
    reference=ROOT/'cache'/(key+'.html')
    if not reference.exists():
        r=requests.get(page,timeout=22)
        r.raise_for_status()
        reference.write_bytes(r.content)
    text=reference.read_text('utf8')
    pagesoup=BeautifulSoup(text,'html.parser')
    if not ('publicdomain/zero/1.0' in text or 'CC0 (public domain)' in text):
        raise ValueError(f'No CC0 license found on {page}')
    if 'freesound' in page:
        url=pagesoup.select_one('[data-static-file-url]')['data-static-file-url']
        artist=page.split('/')[4]
    else:
        source=next(j for j in pagesoup.select('script[type="application/ld+json"]') if 'AudioObject' in j.text)
        metadata=json.loads(source.text)
        url=metadata.get('contentUrl') or re.search(r'https://bigsoundbank.com/UPLOAD/bwf-en/[0-9]+\.wav',text)[0]
        artist=metadata.get('author',metadata.get('creator'))
        if isinstance(artist,dict):artist=artist.get('name')
    suffix=url.rsplit('.',1)[1]
    out=AUDIO/(key+'.'+suffix)
    if not out.exists():
        r=requests.get(url,timeout=40)
        r.raise_for_status()
        out.write_bytes(r.content)
    probe=subprocess.check_output(['ffprobe','-v','error','-select_streams','a:0','-show_entries','stream=codec_name,channels,sample_rate:format=duration','-of','json',str(out)])
    data={'title':pagesoup.title.text.strip(),'artist':artist,'page':page,'url':url,'license':'CC0','sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'metadata':json.loads(probe)}
    out.with_suffix('.'+suffix+'.json').write_text(json.dumps(data,indent=2,ensure_ascii=False),'utf8')
    print(key,artist,url,data['metadata']['format']['duration'],flush=True)
if __name__=='__main__':
    for key,page in PAGES.items():
        try:take(key,page)
        except Exception as e:print(key,str(e))

