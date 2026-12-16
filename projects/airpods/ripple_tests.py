"""Production-resolution exposure test on both sides of the ripple setting."""
from cut import *
from PIL import ImageDraw
folder=HERE/'lens-c'
folder.mkdir(exist_ok=True)
film=Film(1920,4)
beats=[44.96,45.6,46.27,47.48,48.57,49.58,51.58,53.36]
sheet=Image.new('RGB',(3*476+8,len(beats)*294+8),(13,14,16))
pen=ImageDraw.Draw(sheet)
for i,b in enumerate(beats):
    f=round(b*BEAT*FPS)
    for j,v in enumerate([.61,1.,1.29]):
        budget(HERE)
        film.scorestage.water.contrast=v
        img=Image.fromarray(np.ascontiguousarray(film.frame(f/FPS,5)))
        img.save(folder/f'ripple-{f}-{j}.png',compress_level=2)
        x=8+j*476;y=8+i*294
        sheet.paste(img.resize((464,261),Image.Resampling.LANCZOS),(x,y))
        pen.text((x,y+263),f'{b:.2f}     f{f}     {v:.2f}',(204,205,206))
    print(i,f,report(HERE),flush=True)
sheet.save(folder/'ripple.jpg',quality=97)
film.scorestage.water.contrast=1.
for f in [17,337,616,642,665,683,824,989,1034,1064,1087,1159,1261,1323,1700,1838,2046,2183,2215,2216,2288,2349,2397,2403,2405,2554]:
    budget(HERE)
    img=Image.fromarray(np.ascontiguousarray(film.frame(f/FPS,7)))
    img.save(folder/f'hero-{f}.png',compress_level=2)
    print(f,flush=True)
