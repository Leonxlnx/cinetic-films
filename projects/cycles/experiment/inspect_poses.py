"""Independent A/B contact sheets, made from the exact trial and approved art."""
from duet import *
from PIL import ImageDraw,ImageFont
import importlib
FIRST=[337,345,347,349,351,353,355,357,359,362,367,372,376,380,384,388,392,397,403,407]
LANDING=[410,414,418,422,426,428,430,432,434,436,438,440,442,444,445,449,454,461,468,483]
COMPARE=[348,361,370,381,390,398,413,424,431,441,449,471]
def sheet(where,items,cols=4,w=420,ss=1.6):
 h=round(w*9/16)
 rows=(len(items)+cols-1)//cols
 image=Image.new('RGB',(cols*(w+6)+6,rows*(h+26)+6),(39,40,47))
 plot=ImageDraw.Draw(image)
 font=ImageFont.truetype(str(FONT),13)
 for k,(version,f) in enumerate(items):
  if k%4==0:guard.budget(EX,10)
  d=Desk(round(w*ss))
  version.scene(d,f)
  raw=d.pil().resize((w,h),Image.Resampling.LANCZOS)
  x=6+k%cols*(w+6);y=6+k//cols*(h+26)
  image.paste(raw,(x,y))
  plot.text((x+4,y+h+2),f'{version.__name__}    {f}     {f/60.:.2f}s',font=font,fill='#D4D4F5')
 image.save(EX/(where+'.png'))
 print(where,flush=True)
def main(rend,name):
 group=importlib.import_module(rend)
 sheet(name+'-line',[(group,f) for f in FIRST])
 sheet(name+'-exit',[(group,f) for f in LANDING])
 sheet(name+'-compare',[(n,f) for f in COMPARE for n in (t,group)],4,390)
if __name__=='__main__':main(*sys.argv[1:])
