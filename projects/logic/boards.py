"""Light contact sheets for cut and UI review. Use the shared queue."""
from draw import *
from PIL import Image,ImageDraw,ImageFont
import time,importlib
def board(module,stills,name='board',w=640,ncol=2,native=None):
    guard.budget(D,10)
    func=getattr(importlib.import_module(module.split('.')[0]),module.split('.')[-1])
    h=w*9//16
    grid=Image.new('RGB',(w*ncol,(h+20)*ceil(len(stills)/ncol)),(23,23,26))
    d=ImageDraw.Draw(grid)
    font=ImageFont.truetype(str(CACHE/'F490.ttf'),13)
    for i,f in enumerate(stills):
        start=time.perf_counter()
        if not i%20:guard.budget(D,10)
        im=render_image(lambda c:func(c,f),native or w,(native or w)*9//16)
        pic=Image.fromarray(np.ascontiguousarray(im.toarray(colorType=sk.ColorType.kRGBA_8888_ColorType)[:,:,:3]))
        if native:
            pic.save(OUT/f'{name}-{f}.png')
            pic=pic.resize((w,h),Image.Resampling.LANCZOS)
        x,y=i%ncol*w,(i//ncol)*(h+20)
        grid.paste(pic,(x,y))
        d.text((x+4,y+h+2),f'{f}   {f/60:.3f}s',font=font,fill='#dcdce1')
        print(f'{f}  {time.perf_counter()-start:.3f}s',flush=True)
    grid.save(OUT/f'{name}.jpg',quality=93,subsampling=0)
if __name__=='__main__':
    args=sys.argv[1:]
    board(args[0],list(map(int,args[5:])),args[1],int(args[2]),int(args[3]),int(args[4]))
