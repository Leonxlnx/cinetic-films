from get import *
import subprocess as sp
from urllib.parse import quote
songs={json.loads(n['data-track-info'])['handle']:json.loads(n['data-track-info']) for n in page('ketsa').select('[data-track-info]')}
def get_song(handle):
 data=songs[handle]
 s=page(handle,data['url'])
 if not s: return
 lic=list(dict.fromkeys(i['href'] for i in s.select('a[href*="creativecommons.org"]')))
 print(handle,lic,flush=True)
 if any('by/4.0' in l or 'by/3.0' in l for l in lic):
  m=fetch(handle+'.mp3',data['fileUrl'],'private')
  if not m:return
  out=proj/'proof'/f'{handle}.wav'
  sp.run(['ffmpeg','-loglevel','error','-y','-ss','34','-t','5','-i',str(m),'-ar','16000','-ac','1',str(out)])
if __name__=='__main__':
 for key in sys.argv[1:]:
  if key=='air':
   fetch('air.usdz','https://www.apple.com/105/media/us/macbook-air/2026/ff11cb38-708e-4c28-9653-1b01a2f8fd2b/ar/macbook-air-13in-sky-blue.usdz')
   for i in page('guide2').select('img[src*="13-inch"]'):
    url=i['src'].replace('_large.jpg','_large_2x.jpg')
    fetch(url.split('/')[-1].split('__')[0]+'.jpg','https://www.apple.com'+url)
  elif key=='morpho':
   name=files['but3'].split('File:')[-1]; h=hashlib.md5(name.encode()).hexdigest()
   fetch('morpho.jpg',f'https://upload.wikimedia.org/wikipedia/commons/{h[0]}/{h[:2]}/'+quote(name),'assets')
  else:get_song(key)
