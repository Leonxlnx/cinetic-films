"""Windward | compare the three entrances of the floating layer."""
import current
from design import *
from PIL import Image,ImageDraw,ImageFont
def study():
 fs=[1509,1517,1524,1530,1536,1542]
 w=384;h=216
 board=Image.new('RGB',(3*w,6*(h+20)),'#123041')
 legend=ImageDraw.Draw(board)
 font=ImageFont.truetype(str(D/'src/Figtree.ttf'),16)
 for i in [0,1,2]:
  assert_budget()
  current.RECALL_MODE=i
  for j,f in enumerate(fs):
   image=Frame(w)
   draw(image,f)
   x=j%3*w;y=(2*i+j//3)*(h+20)
   rgb=cv.cvtColor(image.pix,cv.COLOR_BGRA2RGB)
   board.paste(Image.fromarray(rgb),(x,y))
   legend.text((x+10,y+h+1),f'{i}    f{f}',font=font,fill='#fdf2d6')
 board.save(D/'stills/layers.jpg',quality=95,subsampling=0)
 current.RECALL_MODE=2
 sheet('latch',[1335,1356,1374,1375,1542,1543,1583,1628,1637,1649,1662,1668,1671,1674,1675,1684,1698,1726,1739,1740,1858,1872,1885,1886],432,4,[1374,1542,1662,1675,1885])
 sheet('fingerprint',[2409,2412,2422,2436,2454,2467,2488,2499,2500,2501,2504,2519,2569,2571,2608,2609],432,4,[2422,2454,2467,2500,2501])
if __name__=='__main__':study()
