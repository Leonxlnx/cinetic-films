"""Second native audition and physical switch test, after the director's notes."""
from native import *
from notes import points
import open_air,cut_motion,deck
def revised():
 samples=[143,147,149,150,151,152,154,157,160,169,
       204,216,222,226,229,232,245,281,299,304,
       322,345,356,375,383,395,406,411,442,451,
       464,545,561,598,652,671,686,695,706,716,
       744,820,841,862,876,899,912,925,930,934,
       939,946,948,954,961,966,1004,1013,1034,1052,
       1053,1077,1092,1118,1199,1510,1515,1519,1524,1527,
       1597,1634,1676,1752,1796,1800,1899,2034,2035,2653,
       94,144,145,146,148,933,935,936,937,938,
       940,941,955,956,957,958,959,960,962,963,
       355,358,411,413,1245,1256,1262,1415,1442,1462,
       807,1126,1344,1355,1363,1387,1558,1671,1777,1781]
 inspect('touch',samples)
 for f,x,y in points():
  if f in (149,939,961):
   frames=list(range(f-6,f+3))
   if not all((proof/f'touch-{j}.jpg').exists() for j in frames):continue
   image=Image.new('RGB',(960,540))
   for j,w in enumerate(frames):
    with Image.open(proof/f'touch-{w}.jpg') as srcim:
     image.paste(srcim.crop((x-160,y-90,x+160,y+90)),(j%3*320,j//3*180))
   image.save(proof/f'check-{f}.jpg',quality=97,subsampling=0)
def beat():
 guard.budget(proj)
 rt=First(1920,quality=3)
 tag='touch-chord'
 dest=proof/(tag+'.mp4');path=output/(tag+'-video.mp4')
 if path.exists():return
 start=1497;end=1534
 encode(path,1920,3,start,end,rt)
 mux(path,dest,start,end)
 info=stats(dest)
 print(json.dumps(info,indent=1))
 receipt(dest,info)
 st=info['streams'][0]
 assert all(st[k]=='bt709' for k in ('color_primaries','color_transfer','color_space'))
if __name__=='__main__':
 revised()
 sp.run([sys.executable,'-c','import changes; changes.beat()'],cwd=src,check=True)
 if not (proof/'bridge-C.mp4').exists():
  sp.run([sys.executable,str(src/'render.py'),'bridge-C','342','1137','--width','960','-q','1'],cwd=src,check=True)

