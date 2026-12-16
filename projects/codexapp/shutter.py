"""Audit sparse, high-velocity moments against a denser sub-shutter integral.
One comparison per edit. Identify each worst patch automatically for inspection.
"""
from gate import *
from PIL import ImageDraw
import numpy as np
from PIL import ImageChops
def rects(im,q=8,w=312,h=144):
    a=im.width//q;b=im.height//q
    layout=np.array(im.convert('L').resize((a,b),Image.Resampling.BOX),dtype='float32')
    layers=np.pad(layout.cumsum(0).cumsum(1),((1,0),(1,0)))
    dx=w//q;dy=h//q
    rv=layers[dy:,dx:]-layers[dy:,:-dx]-layers[:-dy,dx:]+layers[:-dy,:-dx]
    y,x=np.unravel_index(rv.argmax(),rv.shape)
    return int(x*q),int(y*q),int(x*q+w),int(y*q+h)
def stats(delta):
    a=delta.convert('L')
    h=np.array(a.histogram()).astype(int)
    return [round(float(h.dot(np.arange(len(h))))/h.sum(),4),int(h[4:].sum()),int(h[14:].sum()),int(h[32:].sum())]
def study(target,key,frames):
    c=Camera(FORMATS[target])
    tw,th=312,144
    sheet=Image.new('RGB',(256+tw*3,len(frames)*(th+20)),'#191a21')
    d=ImageDraw.Draw(sheet)
    face=font(11)
    rows=[]
    for i,f in enumerate(frames):
        room()
        density,angle=setting(f)
        count=density*c.spec.base
        main=c.picture(f)
        reference=c.picture(f,max(24,count*3),angle)
        delta=ImageChops.difference(main,reference)
        close=rects(delta)
        narrow=round(angle*.73)
        sharper=c.picture(f,count,narrow)
        y=i*(th+20)
        short=main.resize((256,144),Image.Resampling.LANCZOS)
        guide=ImageDraw.Draw(short)
        guide.rectangle(tuple(round(256*q/main.width)for q in close),outline='#ff506d',width=1)
        sheet.paste(short,(0,y))
        record=[f,count,angle,close,stats(delta),stats(delta.crop(close))]
        rows.append(record)
        print(*record,flush=True)
        for j,test in enumerate((main,reference,sharper)):
            sheet.paste(test.crop(close),(256+j*tw,y))
        labels=[str(f),f'Plate     {count} at {angle} degrees','Higher temporal density',f'Narrower shutter  {narrow} degrees']
        for k,pos in zip(labels,(8,264,264+tw,264+tw*2)):
            d.text((pos,y+th+2),k,font=face,fill='white')
    c.finish()
    save(SEE/(key+'.json'),rows)
    sheet.save(V/(key+'.png'))
if __name__=='__main__':
    args=argparse.ArgumentParser()
    args.add_argument('--key',default='shutter-a')
    args.add_argument('--target',default='final')
    args.add_argument('--frames',type=int,nargs='+',default=[221,272,348,539,612,948,1047,1438,1572,1744,2031,2349,2462,2484])
    a=args.parse_args()
    study(a.target,a.key,a.frames)
