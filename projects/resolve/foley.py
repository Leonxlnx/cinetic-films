from source import R,get,REF,soup,re,requests
from concurrent.futures import ThreadPoolExecutor
from zipfile import ZipFile
from pathlib import Path
from urllib.parse import urlparse
import json
links={'pencil':'https://opengameart.org/content/pencil-sounds','metal':'https://opengameart.org/content/metal-impact-sounds','room':'https://opengameart.org/content/fire-crackling'}
def download(k):
 file=get(links[k],'ref/'+k+'.html')
 s=soup(k)
 assert any('creativecommons.org/publicdomain/zero/1.0' in a['href'] for a in s.select('a[href]'))
 print(k,s.select_one('div.field-name-body').get_text(' ',strip=True),flush=True)
 for a in s.select('a[href]'):
  url=a['href'];basename=Path(urlparse(url).path).name
  if url.startswith('https://opengameart.org/sites/default/files/') and re.search(r'\.(?:zip|wav)$',basename):
   dst=get(url,'sound/'+basename,4)
   print(dst.name,dst.stat().st_size,flush=True)
   if dst.suffix=='.zip':
    with ZipFile(dst) as z:
     print(z.namelist(),flush=True)
     for e in z.infolist():
      if e.filename.endswith('.flac') and e.file_size<2**20:
       (R/'sound'/Path(e.filename).name).write_bytes(z.read(e))
if __name__=='__main__':
 with ThreadPoolExecutor(2) as pool:list(pool.map(download,links.keys()))


