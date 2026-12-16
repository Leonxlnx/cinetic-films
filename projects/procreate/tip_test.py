"""Windward | compare two bristle shapes over one independent exposure."""
from flight import *
import tips
from PIL import Image,ImageDraw,ImageFont
def study(f=2413,w=960):
 assert_budget()
 plate=Frame(w)
 broad(plate,f,bird=False)
 b=temporal_bird(plate,f,ID,shutter=.23)
 before=Frame(w);before.pix[:]=plate.pix
 before.draw(b)
 before.save('stills/contact-base.jpg')
 x0,y0,r,low=490,80,960,356
 width,height=r-x0,low-y0
 board=Image.new('RGB',(width*2,(height+24)*2),'#123047')
 icon=ImageDraw.Draw(board)
 face=ImageFont.truetype(str(D/'src/Figtree.ttf'),16)
 def tile(image,slot,label):
  x=slot%2*width;y=slot//2*(height+24)
  board.paste(image.crop((x0,y0,r,low)),(x,y))
  icon.text((x+10,y+height+1),label,font=face,fill='#DFE8DD')
 tile(Image.fromarray(cv.cvtColor(before.pix,cv.COLOR_BGRA2RGB)),0,'Original wing at f'+str(f))
 original=D/'review/proof-audit'/f'f{f:04d}.png'
 if original.exists():tile(Image.open(original).convert('RGB'),1,'Scored proof')
 else:tile(Image.fromarray(cv.cvtColor(before.pix,cv.COLOR_BGRA2RGB)),1,'Uncovered')
 for i in [1,2]:
  after=Frame(w)
  after.clear(SALT)
  after.trace(plate.pix,advancing(w),2407-f+tips.wick_delay(f),soft=.85)
  tips.paint(after.c,f,i)
  after.draw(b)
  tile(Image.fromarray(cv.cvtColor(after.pix,cv.COLOR_BGRA2RGB)),1+i,'Feather streak '+str(i))
 board.save(D/'stills/quills.jpg',quality=97,subsampling=0)
if __name__=='__main__':study()
