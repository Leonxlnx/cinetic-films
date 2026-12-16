"""One-to-one pixel plates and labels for comparing contact, occlusion and seams."""
from cut import *
import argparse
from PIL import ImageDraw

# Probe actual presentation frames. Crop coordinates are measured on the
# 1920 master and copied at one-to-one scale, including highly reflective edges.
POINTS=[
    ('arrival',.41,1260,379),
    ('amber',10.94,540,436),
    ('press',20.025,1517,487),
    ('selector',20.84,751,508),
    ('circle',21.933,963,528),
    ('seal',22.16,924,519),
    ('stem',26.82,1454,537),
    ('rim',31.96,941,572),
    ('weave',34.49,941,533),
    ('street',37.51,959,509),
    ('shore',47.98,1199,510),
    ('pressure',50.12,1021,631),
    ('silk',59.78,1274,451),
    ('seat',75.68,1050,495),
    ('hinge',77.84,978,431),
    ('oxide',84.23,936,465)]
def main(args):
    folder=HERE/args.name
    folder.mkdir(exist_ok=True)
    master=Film(args.width,args.samples)
    band=Image.new('RGB',(1492,5*290+6),(9,9,10))
    pen=ImageDraw.Draw(band)
    for i,(tag,b,x,y) in enumerate(POINTS):
        budget(HERE)
        f=round(b*BEAT*FPS)
        img=Image.fromarray(np.ascontiguousarray(master.frame(f/FPS)))
        img.save(folder/(tag+'.png'),compress_level=2)
        sx=args.width/1920
        x=round(x*sx);y=round(y*sx)
        block=img.crop((x-371,y-224,x+371,y+224))
        mini=block.resize((371,224),Image.Resampling.LANCZOS)
        px=6+i%4*371;py=6+i//4*290
        band.paste(mini,(px,py))
        pen.text((px,py+229),f'{tag}        f{f}        {f/FPS:.3f}s',(209,210,215))
        print(tag,f,flush=True)
    band.crop((0,0,1492,4*290+6)).save(folder/'proof.jpg',quality=96)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--name',default='lens-b')
    main(p.parse_args())
