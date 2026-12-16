from base import *
from PIL import Image,ImageDraw,ImageFont,ImageOps
def board(items,key,size,cols=2):
    w,h=size
    out=Image.new('RGB',(cols*w,((len(items)+cols-1)//cols)*(h+18)),(28,30,39))
    d=ImageDraw.Draw(out)
    for i,p in enumerate(items):
        room()
        with Image.open(p)as q:
            q.draft("RGB",size)
            thumb=ImageOps.contain(q,size,Image.Resampling.LANCZOS)
            x,y=i%cols*w,i//cols*(h+18)
            out.paste(thumb,(x+(w-thumb.width)//2,y+(h-thumb.height)//2))
            d.text((x+4,y+h+2),p.name+'    '+str(q.size),fill='white')
    out.save(SEE/(key+'.jpg'),quality=92,optimize=True)
if __name__=='__main__':
    folder=H.parent.parent/'work/take7'
    files=[folder/'others15.jpg',folder/'reviewer/chase/12-tooltip.jpg',folder/'reviewer/chase/06-ui.jpg',folder/'reviewer/plate/03-controls.jpg']
    board(files,'other',(550,392))
    board(sorted(p for p in RAW.iterdir()if p.suffix in ('.png','.jpg','.webp')and 'guide1.' not in p.name),'sites',(490,279))
