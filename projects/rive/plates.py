"""Small, nonsequential design boards. Heavy batches enter the studio gate."""
from motion import *
from PIL import Image,ImageDraw,ImageFont
import importlib
def board(module,name,ncols,width,times):
    draw=importlib.import_module(module).show
    h=round(width*9/16)
    width=round(h*16/9)
    duration=math.ceil(len(times)/ncols)
    gutter=3
    panel=Image.new('RGB',(ncols*(width+gutter)+gutter,duration*(h+20)+4),'#26252A')
    pen=ImageDraw.Draw(panel)
    font=ImageFont.truetype(str(A/'Inter.ttf'),12)
    start=time.monotonic()
    surface,c,array=sheet(h)
    for i,f in enumerate(times):
        c.save();draw(c,f);c.restore()
        x=(i%ncols)*(width+gutter)+gutter;y=(i//ncols)*(h+20)+3
        panel.paste(Image.fromarray(array).convert('RGB'),(x,y))
        msg=f'{int(f):04}   {f/60:5.2f}s'
        pen.text((x+4,y+h+1),msg,'#CBCAFA',font=font)
    fn=P/f'{name}.jpg'
    panel.save(fn,quality=95,subsampling=0)
    print(fn.name,len(times),'designs',round(time.monotonic()-start,3),'sec',flush=True)
if __name__=='__main__':
    mod,name,cols,width,*frames=sys.argv[1:]
    board(mod,name,int(cols),int(width),list(map(int,frames)))
