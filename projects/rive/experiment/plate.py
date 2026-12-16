"""Per-tick comparison proof. A matched phone-scale strip is included."""
from answer import *
from PIL import Image,ImageDraw,ImageFont
def compare(f,size=900,tight=False):
    owner,c,array=sheet(size)
    for i,kind in enumerate(('approved','double','tight' if tight else 'angle')):
        with tx(c,0,360*(i-1)),win(c,0,360,1920,360):
            # drawPaint clears the clip; the three alternatives share one time.
            draw(c,f,kind)
    im=Image.fromarray(array).convert('RGB')
    w,h=im.size
    page=Image.new('RGB',(w,h+145),'#222124')
    page.paste(im,(0,0))
    d=ImageDraw.Draw(page)
    font=ImageFont.truetype(str(A/'Mono.ttf'),18)
    small=ImageFont.truetype(str(A/'Mono.ttf'),14)
    for i,kind in enumerate(('Approved','Two uprights','Narrow stems' if tight else 'Folded v')):
        y=int(i*size/3)
        d.text((16,y+11),kind,font=font,fill='#545258')
        d.line((0,y,w,y),fill='#B7B6B7',width=1)
        thumb=im.crop((0,y,w,y+size//3)).resize((320,60),Image.Resampling.LANCZOS)
        x=int(w/6+(i-1)*w/3+w/3)-160
        page.paste(thumb,(x,h+42))
        d.text((x,h+14),kind,font=small,fill=PAPER)
    d.text((20,h+117),f'Native f{f}    bass {feed(f)[0]:.3f}    treble {feed(f)[1]:.3f}',font=small,fill=PAPER)
    page.save(EX/(('stems-' if tight else 'choice-')+str(f)+'.png'))
if __name__=='__main__':compare(int(sys.argv[1]),int(sys.argv[2]) if len(sys.argv)>2 else 810,'tight' in sys.argv)
