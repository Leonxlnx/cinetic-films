"""Time-indexed stills for drawing review. It deliberately produces no video."""
from opening import *
from PIL import Image,ImageDraw,ImageFont
STILLS=D/'stills'
def draw(frame,f):
 if f<686:
  inkflow(frame,f)
 elif f<1371:
  from listening import listen
  listen(frame,f)
 elif f<1886:
  from current import undulate
  undulate(frame,f)
 elif f<2126:
  from brine import loopshown,oceanwipe
  loopshown(frame,f);oceanwipe(frame,f)
 else:
  from flight import fly
  fly(frame,f)
def sheet(which,frames,width=480,cols=3,individual=()):
 assert_budget()
 height=round(width*9/16)
 size=24 if width>=480 else 20
 board=Image.new('RGB',(cols*width,math.ceil(len(frames)/cols)*(height+size)),'#123041')
 legend=ImageDraw.Draw(board)
 face=ImageFont.truetype(str(D/'src/Figtree.ttf'),size-5)
 for i,f in enumerate(frames):
  t0=time.process_time();assert_budget()
  surf=Frame(1920 if f in individual else width)
  draw(surf,f)
  if f in individual:surf.save(f'stills/{which}-{f:04d}.jpg')
  rgb=cv.cvtColor(surf.pix,cv.COLOR_BGRA2RGB)
  rgb=cv.resize(rgb,(width,height),interpolation=cv.INTER_AREA) if f in individual else rgb
  pic=Image.fromarray(rgb)
  x=(i%cols)*width;y=(i//cols)*(height+size)
  board.paste(pic,(x,y))
  legend.text((x+10,y+height+1),f'f{f}   {f/60:.2f} s',fill='#dedbcc',font=face)
  elapsed=time.process_time()-t0
  print(f'f{f:04d} — {elapsed:.3f}s CPU, alpha ≥ {np.min(surf.pix[:,:,3])}'.replace('—','-').replace('≥','>='),flush=True)
 board.save(STILLS/(which+'.jpg'),quality=94,subsampling=0)
 return board
def plan(name):
 if name=='intro':
  if '--rebake' in sys.argv:bake('crown')
  sheet('intro',[0,9,21,24,44,59,80,96,116,132,142,156,182,214,258,286,312,356,399,423,461,505,519,547,578,625,647,678],432,4,[0,80,116,399,578])
 elif name=='gust':
  sheet('gust',[686,703,731,772,799,825,846,887,917,943,962,980,991,1028,1032,1061,1070,1124,1171,1200,1227,1272,1340,1369],480,4,[772,887,1028,1061,1227])
 elif name=='surf':
  sheet('surf',[1371,1383,1401,1424,1450,1512,1532,1549,1583,1609,1625,1640,1661,1688,1716,1742,1762,1782,1800,1824,1842,1858,1871,1885],480,4,[1424,1583,1661,1800,1885])
 elif name=='flight':
  sheet('flight',[1886,1903,1947,1998,2040,2104,2147,2195,2229,2242,2265,2281,2294,2314,2332,2355,2372,2399,2427,2461,2497,2514,2538,2558,2572,2583,2600,2620],480,4,[1947,2104,2265,2355,2427,2583])
 else:raise KeyError(name)
if __name__=='__main__':
 if sys.argv[1].isdigit():
  surf=Frame(int(sys.argv[2]) if len(sys.argv)>2 else 1152)
  f=int(sys.argv[1]);draw(surf,f)
  surf.save('stills/design-'+str(f)+'.jpg')
 else:plan(sys.argv[1])

