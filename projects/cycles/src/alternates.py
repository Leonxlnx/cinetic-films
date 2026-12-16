from obtain import *
tech='https://freemusicarchive.org/music/techtheist/fma2021-part-2/'
tracks={421:'422a8-glitch',422:'44108-transistor',423:'47032-758',424:'aesynchv6'}
def check(i):
 url=tech+tracks[i]+'/'
 doc=page('t'+str(i),url)
 normalized=html.unescape(doc.replace('\\/','/'))
 grants=set(ln.rstrip('/') for ln in links(normalized,'creativecommons.org/licenses/'))
 if grants!={'https://creativecommons.org/licenses/by/4.0'}:
  print('Unverified',i,grants);return
 data=raw('t'+str(i))
 j=data.find('is licensed under')
 k=data.find('Track info')
 print(i,data[:52],data[j-47:j+128],data[k:k+312].encode('ascii','replace').decode(),flush=True)
 if 'a condition' in data.lower() or 'Explicit Radio-Safe' not in data:print('Not using',i);return
 urls=list(dict.fromkeys(re.findall(r'https://files\.freemusicarchive\.org/[\w\-./]+\.mp3',normalized)))
 if not urls:raise ValueError(('No download',i))
 print(i,'CC BY 4.0',urls[:2],flush=True)
 a=get('t'+str(i)+'.mp3',urls[0],private)
 if len(a)<20000 or a[:3] in [b'<!D',b'<ht']:raise ValueError('Not a track')
if __name__=='__main__':
 for i in tracks:
  try:check(i)
  except Exception as e:print(type(e),e)
