"""Independent design checks. This module never writes video."""
from exposure import *
import mix as score_maker
import traceback

def alternates(ex):
    rows=[('windows',454),('vanes',478),('bleed',1017),('name',2550)]
    paper=Image.new('RGB',(1408,len(rows)*(396+23)),(28,31,37));pen=ImageDraw.Draw(paper)
    for j,(label,f) in enumerate(rows):
        for i in [0,1]:
            ex.film.words.alternative=bool(i);ex.film.binding.alt=bool(i);ex.film.seal.alternative=bool(i)
            image=ex.rgb(f)
            write_jpg(image,f'alt-{label}-{i}.jpg',97)
            tile=Image.fromarray(image).resize((704,396),Image.Resampling.LANCZOS)
            x=i*704;y=j*419
            paper.paste(tile,(x,y))
            pen.text((x+4,y+400),f'{label} {f}  {("A","B")[i]}',fill=(214,226,240))
    paper.save(P/'alternates.jpg',quality=96,subsampling=0)
    ex.film.words.alternative=False;ex.film.binding.alt=False;ex.film.seal.alternative=True

def native_details():
    stats()
    sample=Exposure(1920,quality=2,study=True,samples=4)
    warm=time.monotonic()
    alternates(sample)
    detail=[(34,989,496),(112,1102,566),(163,961,548),(351,732,692),(895,1040,535),
            (1011,977,551),(1225,833,608),(1546,1114,512),(1729,960,393),
            (1832,923,476),(2095,960,542),(2286,967,507),(2588,960,540)]
    page=Image.new('RGB',(3*475,5*290),(28,31,37));pen=ImageDraw.Draw(page)
    for i,(k,x,y) in enumerate(detail):
        a=time.monotonic()
        rgb=sample.rgb(k)
        elapsed=time.monotonic()-a
        print(k,round(elapsed,4),flush=True)
        if k==2588:
            region=np.abs(rgb.astype('i2')-rgb[0,0]).max(axis=-1)>41
            ys,xs=np.where(region)
            print('Measured lock',xs.min(),xs.max(),ys.min(),ys.max(),'center',(xs.min()+xs.max())*.5,(ys.min()+ys.max())*.5)
        write_jpg(rgb,f'art-{k}.jpg',98)
        th=Image.fromarray(rgb[y-131:y+131,x-236:x+236])
        col=i%3*475;row=i//3*290
        page.paste(th,(col,row));pen.text((col+4,row+267),str(k),fill=(214,226,240))
        guard.budget(D,10)
    page.save(P/'art-detail.jpg',quality=98,subsampling=0)
    print('Design detail',sample.calls,'samples in',round(time.monotonic()-warm,2),'s',flush=True)
    sample.release()
    print(guard.report(D))
if __name__=='__main__':
    ok=True
    for fn in (score_maker.audition,native_details):
        try:fn()
        except Exception:
            ok=False;traceback.print_exc()
    print('Check completed',ok,flush=True)
    if not ok:sys.exit(1)
