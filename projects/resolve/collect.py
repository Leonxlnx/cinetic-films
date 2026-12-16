from source import *
from PIL import Image
spec={'resolve':[25,26,27,28,29,30,31,32,39,51,57,63,65,58],'edit':[7,44,50],'color':[12,35,3,44],'fusion':[6,8,9,10,11],'fairlight':[8,11,12]}
def refs(k):
 s=soup(k)
 if k=='resolve':
  get(s.select('link[rel="stylesheet"]')[-1]['href'],'ref/site.css')
 for i in spec[k]:
  tag=s.select('img')[i]
  try:
   candidates=[r.strip().split()[0] for r in tag.get('srcset','').split(',') if r.strip()]
   full=next((x for x in candidates if 'lg@2x' in x),None) or next((x for x in candidates if '@2x' in x),None) or tag.get('src')
   if not full: continue
   dst=f'ref/{k}-{i:02}.jpg'
   try:file=get(full,dst)
   except Exception:file=get(tag['src'],dst)
   print(dst,Image.open(file).size,tag.get('alt','')[:30],flush=True)
  except Exception as e: print(str(e))
def nak(k):
 pages[k]='https://creatorchords.com/music/'+k+'/'
 read(k)
 s=soup(k)
 urls=re.findall(r'https?://[^\s"<>]{3,195}?\.mp3',str(s))
 if not urls:return
 nm=next(x for x in urls if k.lower() in x.lower())
 file=get(nm,'sound/'+k+'.mp3')
 print(file,file.stat().st_size,flush=True)
with concurrent.futures.ThreadPoolExecutor(4) as pool:
 list(pool.map(lambda k:refs(k) if k in spec else nak(k), ['impact','trailer','cybertrooper',*list(spec)]))
