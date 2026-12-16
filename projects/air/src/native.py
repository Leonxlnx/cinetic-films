"""One-off samples of the heavy poses before picture lock."""
from render import *
def inspect(tag='full',times=None,q=3):
 guard.budget(proj)
 rt=First(1920,quality=q)
 if times is None:
  times=[5,39,66,95,148,149,150,151,154,166,200,248,281,300,314,343,407,451,463,495,
   550,582,638,679,750,799,845,928,943,956,1002,1034,1092,1161,1198,1205,1268,1329,1387,1431,1510,1527,1549,1597,1634,1676,1752,1796,1800,1830,1875,1917,1947,2017,2034,2035,2107,2157,2192,2229,2249,2250,2274,2314,2367,2368,2406,2490,2601,2699]
 timing=[];pictures=[]
 for i,f in enumerate(times):
  t=time.monotonic()
  im=exposure(rt,f,q,1920)
  timing.append([f,round(time.monotonic()-t,4),*samples(f,q,1920)])
  print(timing[-1],guard.report(proj) if i%10==0 else '',flush=True)
  photo=Image.fromarray(im).convert("RGB")
  photo.save(proof/f'{tag}-{f}.jpg',quality=97,subsampling=0)
  pictures.append((f,photo))
  if len(pictures)==10 or i==len(times)-1:
   assemble(pictures,proof/f'{tag}-sheet-{i//10}.jpg',526,2)
   pictures=[]
 (proof/f'{tag}-timing.json').write_text(json.dumps(timing),encoding='utf-8')
 print('Elapsed',sum(x[1] for x in timing),guard.report(proj),flush=True)
if __name__=='__main__':
 inspect(sys.argv[1] if len(sys.argv)>1 else 'full',[int(x) for x in sys.argv[2:]] or None)
