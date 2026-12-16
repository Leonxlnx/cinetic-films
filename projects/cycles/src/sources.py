from obtain import *
from zipfile import ZipFile
tracks={
 159:'vanishing-point-dance-deep-focused-determined',
 93:'algorhythm-electronica-idm-cerebral',
 74:'jouhatsu-electronica-glitch-deep-moody',
 92:'strange-attractor-electronica-idm-cerebral',
 87:'sinergy-dark-cerebral-dance-electronica',
 77:'deified-fractals-electronica-calm-wistful',
 135:'emergent-phenomena-electronica-progressive'}
def track(i):
 url=record+'/'+tracks[i]+'/'
 doc=page('t'+str(i),url)
 normalized=html.unescape(doc.replace('\\/','/'))
 grants=set(ln.rstrip('/') for ln in links(normalized,'creativecommons.org/licenses/'))
 if grants!={'https://creativecommons.org/licenses/by/4.0'}:
  print('Unverified',i,links(normalized,'creativecommons')[:4]);return
 urls=list(dict.fromkeys(re.findall(r'https://files\.freemusicarchive\.org/[\w\-./]+\.mp3',normalized)))
 if not urls:raise ValueError(('No download',i))
 print(i,'CC BY 4.0',urls[:2],flush=True)
 a=get('t'+str(i)+'.mp3',urls[0],private)
 if len(a)<20000 or a[:3] in [b'<!D',b'<ht']:raise ValueError('Not a track')
def image_lookup(name):
 imgs=[l for l in re.findall(r'<img [^>]+>',cache(name)) if 'w=1440' in l]
 return [(html.unescape(re.search(r'src="([^"]+)',im).group(1)),im.split('alt="')[-1].split('"')[0]) for im in imgs]
def images():
 for name,ids in [('intelligence',[0,1,4,5]),('triage',[0]),('cycle',[0,2,4]),('requests',[0,3]),('github',[8,13]),('intercom',[3,4])]:
  data=image_lookup(name)
  for i in ids:
   url,caption=data[i]
   print(name,i,caption[:54],flush=True)
   try:get(f'{name}-{i}.png',url)
   except Exception as exc:
    print('full',exc,flush=True)
    try:get(f'{name}-{i}.png',url.split('?')[0])
    except Exception as exc:print('raw',exc,flush=True)
def brand():
 get('Linear-Brand-Assets.zip',links(cache('brand'),'.zip')[0])
 with ZipFile(ref/'Linear-Brand-Assets.zip') as archive:
  for slug in ['wordmark-light.svg','wordmark-dark.svg','logo-light.svg','logo-dark.svg']:
   (assets/slug).write_bytes(archive.read(slug))
if __name__=='__main__':
 for name in sys.argv[1:]:
  try:
   if name=='brand':brand()
   elif name=='images':images()
   elif name=='license':page('cc-legal','https://creativecommons.org/licenses/by/4.0/legalcode.en')
   else:track(int(name))
  except Exception as exc:print('error',name,repr(exc),flush=True)
