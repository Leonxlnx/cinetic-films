"""One-to-one comparisons of the two reflected-strip paths."""
from glint import *
from PIL import ImageDraw
import json,argparse

def compare(folder,name,style,levels,frames,response):
    w=352;h=w*9//16
    film=Trial(w,4,response)
    center=(1084,888) if style==1 else (1044,493)
    crop=S(1920./w,1920./w,1.)@T(1.-center[0]/960.,center[1]/540.-1.,0.)
    old=core.project
    core.project=lambda h,d:crop@old(h,d)
    film.lines.draw=lambda *a,**kw:None
    sheet=Image.new('RGB',(6+(w+6)*len(levels),6+(h+28)*len(frames)),(11,12,16))
    pen=ImageDraw.Draw(sheet)
    stats=[]
    try:
        for i,k in enumerate(frames):
            base=None
            for j,strength in enumerate(levels):
                budget(HERE)
                film.set_style(style,strength)
                rgb=np.ascontiguousarray(film.frame(k/60.))
                if j==0:base=rgb.astype('i2')
                delta=rgb-base
                mask=delta[:,:,1]>25
                yy,xx=np.nonzero(mask)
                r=dict(frame=k,scale=strength,lit=int(mask.sum()),peak=int(delta[:,:,1].max()))
                if len(xx):
                    r.update(x=round(float(xx.mean()+center[0]-w//2),2),y=round(float(yy.mean()+center[1]-h//2),2),
                             extent=[int(xx.max()-xx.min()),int(yy.max()-yy.min())])
                stats.append(r)
                x=6+j*(w+6);y=6+i*(h+28)
                sheet.paste(Image.fromarray(rgb),(x,y))
                pen.text((x+1,y+h+3),f'f{k}      {strength}     {r["lit"]} px     {r["peak"]}',(204,214,220))
    finally:core.project=old
    sheet.save(folder/f'{name}.png',compress_level=2)
    (folder/f'{name}.json').write_text(json.dumps(stats,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--style',type=int,default=1)
    p.add_argument('--response',type=int,default=1)
    p.add_argument('--folder',default='glint-a')
    p.add_argument('--name',default='calibration')
    p.add_argument('--levels',type=float,nargs='+',default=[0.,1.,3.,7.])
    p.add_argument('--frames',type=int,nargs='+',default=[2216,2219,2223,2227,2231])
    a=p.parse_args()
    folder=HERE/a.folder;folder.mkdir(exist_ok=True,parents=True)
    compare(folder,a.name,a.style,a.levels,a.frames,a.response)
