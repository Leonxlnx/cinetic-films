from pathlib import Path
import sys, json,io,textwrap,math
base=Path(__file__).parent.resolve()
sys.path.insert(0,str(base.parents[1]/'projects'))
import guard;guard.gentle()
from PIL import Image,ImageFont,ImageDraw
def view(name):
 d=base/name
 return json.loads((d/'trace.json').read_bytes())
def get(f,r):
 f.seek(r[2])
 return Image.open(io.BytesIO(f.read(r[3])))
def sheet(name,ranges,width=216,cols=5,target=None,cap=0):
 t=view(name)
 rows=t['data']
 F=t['info']['fps']
 h=round(width*9/16)
 H=h+20
 nums=[]
 for k in ranges:
  nums+=list(range(*k)) if isinstance(k,tuple) else list(k)
 nums=[i for i in nums if i>=0 and i<len(rows)]
 black='#121418'
 result=Image.new('RGB',((width+2)*cols+2,H*math.ceil(len(nums)/cols)+3+cap),black)
 p=ImageDraw.Draw(result)
 font=ImageFont.truetype('C:/Windows/Fonts/consola.ttf',size=11 if width<230 else 13)
 with (base/name/'frames.dat').open('rb') as f:
  for j,i in enumerate(nums):
   r=rows[i]
   a=get(f,r).resize((width,h),Image.Resampling.LANCZOS)
   x=2+j%cols*(width+2);y=2+j//cols*H+cap
   result.paste(a,(x,y))
   p.text((x+1,y+h+2),f'{i:04d}  {r[1]:05.2f}s  {round(r[5]*100):2d}%  {round(r[12]):3d}dB','#bbe8ff',font)
   if r[-1]>=0:
    o=t['onsets'][r[-1]]
    if abs(o['t']-r[1])<.51/F:
     p.rectangle((x+width-9,y+h+5,x+width-3,y+h+12),'#fb9462')
 if target:result.save(target,quality=92,optimize=False,subsampling=0)
 return result
def inspect(name,ranges):
 t=view(name)
 print(name, '|',','.join(str(r) for r in t['peaks']))
 for ra in ranges:
  l=range(*ra) if isinstance(ra,tuple) else ra
  a,b=t['data'][min(l)][1]-.06,t['data'][min(len(t['data'])-1,max(l))][1]+.06
  ons=[o for o in t['onsets'] if a<=o['t']<=b]
  print(f'{a:.2f}-{b:.2f}',','.join(f"{o['t']:.3f}" for o in sorted(ons,key=lambda x:-x['strength'])[:10]))
if __name__=="__main__":
 for item in sys.argv[1:]:
  name,*args=item.split('/')
  ranges=[tuple(map(int,arg.split(':'))) if ':' in arg else list(map(int,arg.split(','))) for arg in args]
  inspect(name,ranges); sheet(name,ranges,target=base/name/'detail.jpg')
