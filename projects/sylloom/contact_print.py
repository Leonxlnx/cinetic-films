"""Private detail proof. Keep a clean native crop around each chosen point."""
from camera import Photo, P, cv2, guard
from PIL import Image,ImageFont,ImageDraw
import json

def print_crops(decoded=False):
    data=json.loads((P/'details.json').read_text('utf-8-sig'))
    assert 10<=len(data)<=15
    columns=3
    w,h=320,184
    dx,dy=w+8,h+32
    art=Image.new('RGB',(columns*dx+8,dy*((len(data)+columns-1)//columns)+8),(20,13,31))
    canvas=ImageDraw.Draw(art)
    face=ImageFont.truetype(str(P/'assets'/'Onest.ttf'),13)
    cam=None if decoded else Photo()
    for i,(k,x,y) in enumerate(data):
        if decoded:
            pix=cv2.imread(str(P/'proof'/'final-frames'/f'frame-{k:04}.png'),cv2.IMREAD_COLOR)
            assert pix.shape==(1080,1920,3)
        else:
            pix=cam.shoot(k)
        left=min(1920-w,max(0,x-w//2))
        top=min(1080-h,max(0,y-h//2))
        pic=cv2.cvtColor(pix[top:top+h,left:left+w,:3],cv2.COLOR_BGR2RGB)
        x0=8+i%columns*dx;y0=8+i//columns*dy
        art.paste(Image.fromarray(pic),(x0,y0))
        canvas.text((x0+2,y0+h+7),f'{k:04}      x {x}   y {y}',font=face,fill=(229,216,251))
        for a,b in [(x0+x-left,y0-2),(x0+x-left,y0+h+2),
                    (x0-2,y0+y-top),(x0+w+2,y0+y-top)]:
            canvas.rectangle((a-1,b-1,a+1,b+1),fill=(234,194,88))
    fp=P/'proof'/('final-details.png'if decoded else 'points.png')
    art.save(fp,compress_level=3)
    print(fp.name,flush=True)

if __name__=='__main__':
    guard.budget(P,10)
    print_crops()
