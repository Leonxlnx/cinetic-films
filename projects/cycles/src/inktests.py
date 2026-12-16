"""Independent early poses to compare solid letter groups, optically registered cuts and older offset inks."""
from ink import *
import opening as o,exposure as e
import cv2
from PIL import ImageDraw,ImageFont
cv2.setNumThreads(1)
def legacy(d,f,scale,x,y,nx,ny,first,u0,u1):
 joint=1.-ease(f,0.,12.)
 with d.pose(x-nx*scale,y-ny*scale,scale):
  if first>.002:
   colors=[color(c,WHITE,1.-first) for c in TRIO]
   o.faceted(d,o.NUM,[u0/scale,u1/scale],colors,[(-12.*joint,-12.*joint),(0.,0.),(15.*joint,15.*joint)],nx,ny)
  else:d.text(o.NUM,WHITE)
def diagonal(d,f,scale,x,y,nx,ny,first,u0,u1):
 with d.pose(x-nx*scale,y-ny*scale,scale):
  if f>=53.:d.text(o.NUM,WHITE)
  else:o.faceted(d,o.NUM,[-45.,47.],o.customer_ink(f),None,nx,ny)
def balance(d,f,scale,x,y,nx,ny,first,u0,u1):
 with d.pose(x-nx*scale,y-ny*scale,scale):
  if f>=53.:d.text(o.NUM,WHITE)
  else:
   colors=o.customer_ink(f)
   for ink,c in zip((o.THREE.select('Th'),o.THREE.select('r',0),o.THREE.select('ee')),colors):
    d.text(ink,c)
def study():
 original=o.first_ink
 modes=[('offset',legacy),('diagonal',diagonal),('T / hr / ee',original),('Th / r / ee',balance)]
 poses=[3,19,32,44]
 w=416;h=234
 board=Image.new('RGB',(4*(w+6)+6,4*(h+26)+6),(40,42,50))
 draw=ImageDraw.Draw(board)
 font=ImageFont.truetype(str(FONT),13)
 for j,(label,ink) in enumerate(modes):
  guard.budget(proj,10)
  o.first_ink=ink
  for k,f in enumerate(poses):
   data=e.frame(f,960)
   rgb=cv2.cvtColor(cv2.resize(data,(w,h),interpolation=cv2.INTER_AREA),cv2.COLOR_BGRA2RGB)
   ix=6+k*(w+6);iy=6+j*(h+26)
   board.paste(Image.fromarray(rgb),(ix,iy))
   draw.text((ix+4,iy+h+2),label+f'     {f:04d}',font=font,fill='#DCE1FF')
 o.first_ink=original
 board.save(proof/'first-ink.png')
def detail():
 original=o.first_ink
 modes=[('offset',legacy),('diagonal',diagonal),('letter',original),('balance',balance)]
 w=769;h=268
 board=Image.new('RGB',(2*(w+6)+6,2*(h+26)+6),(40,42,50))
 draw=ImageDraw.Draw(board)
 font=ImageFont.truetype(str(FONT),13)
 for j,(label,ink) in enumerate(modes):
  o.first_ink=ink
  data=e.still(0,1920,crop=(576,406,w,h))
  rgb=cv2.cvtColor(data,cv2.COLOR_BGRA2RGB)
  ix=6+(j%2)*(w+6);iy=6+(j//2)*(h+26)
  board.paste(Image.fromarray(rgb),(ix,iy))
  draw.text((ix+4,iy+h+2),label,font=font,fill='#DCE1FF')
 o.first_ink=original
 board.save(proof/'first-ink-detail.png')
if __name__=='__main__':
 guard.budget(proj,10)
 study()
 detail()
