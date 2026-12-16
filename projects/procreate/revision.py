"""Windward | revised storyboard with alternate joins and indexes into the live artwork."""
from flight import *
from design import sheet
def fold():
 if '--rebake' in sys.argv:
  for name in ('crown','sleeve','twill'):bake(name)
 sheet('fold',[140,153,172,192,551,578,614,634,760,781,800,837,939,942,943,948,966,1007,1065,1274,1285,1286,1306,1316,1539,1657,1674,1711,1838,1845,1846,1875],432,4,[153,578,943,1674,1846])
def wing():
 sheet('wing',[2166,2174,2181,2189,2195,2208,2227,2229,2312,2351,2363,2418,2434,2449,2466,2488,2554,2563,2571,2580,2593,2600,2609,2610],432,4,[2227,2229,2351,2434,2571,2610])
def precision():
 sheet('spar',[118,132,142,146,153,159,165,171,182,208,967,981,994,1007,1286,1295],464,4,[146,171,994])
 sheet('ledge',[2125,2126,2166,2170,2174,2179,2185,2191,2197,2207,2219,2228,2229,2257,2311,2324,2348,2357,2362,2369],464,4,[2170,2179,2185,2191,2197,2357])
def framings():
 from PIL import Image,ImageDraw,ImageFont
 import design
 frames=[2125,2126,2171,2199,2228,2229]
 width=384;h=216
 out=Image.new('RGB',(width*len(frames),3*(h+24)),'#123041')
 labels=ImageDraw.Draw(out)
 ft=ImageFont.truetype(str(D/'src/Figtree.ttf'),16)
 def pose_only(p):
  return 'x%.0f y%.0f k%.2f r%.1f'%(p.x,p.y,p.s,p.rot)
 for v,view in enumerate(VIEWS):
  for j,f in enumerate(frames):
   a=Frame(width)
   if 2126<=f<2229:turning(a,f,view)
   else:design.draw(a,f)
   rgb=cv.cvtColor(a.pix,cv.COLOR_BGRA2RGB)
   out.paste(Image.fromarray(rgb),(width*j,(h+24)*v))
   labels.text((width*j+5,(h+24)*v+h+2),f'{v}   f{f}    '+pose_only(view),font=ft,fill='white')
 out.save(D/'stills/folds-candidates.jpg',quality=94,subsampling=0)
if __name__=='__main__':
 if '--poses' in sys.argv:
  precision();framings()
  if '--audio' in sys.argv:
   from mix import prepare
   prepare()
 else:fold();wing()
