"""High-contrast diagnostics on 1080 rendering, including per-pixel time slices.

Every scanline is taken *before* resizing or codec quantization. Compare the
native single exposure with the adaptive shutter. Read top to bottom in time.
A moving edge should draw a smooth curve. Short teeth and isolated points
flag candidates for manual inspection. Statistics screen candidate regions,
they are not a general replacement for watching the film.
"""
from cut import *
import argparse,json
from PIL import ImageDraw
import cv2 as cv
cv.setNumThreads(2)

CHECKS=[
 ('Fine port',984,1000,595,388,525),
 ('Probe',1034,1052,592,388,536),
 ('Avenue',1271,1289,549,406,571),
 ('Blocks',1365,1385,580,403,578),
 ('Crest',1456,1476,672,427,630),
 ('Silver',1496,1516,360,647,764),
 ('Wave',1562,1580,603,697,842),
 ('Seat',2317,2333,597,363,496)
]

def metrics(buffers):
    high=[];sub=[];sharp=[];pops=[]
    kernel=np.ones((5,5),'u1')
    for t in range(1,len(buffers)-1):
        a,b,c=buffers[t-1:t+2]
        n=cv.dilate(np.maximum(a,c),kernel)
        y=b.astype('f4')
        z=np.maximum(y-n,.0)
        outrider=np.maximum(.0,y-cv.medianBlur(b,3))
        d=(a.astype('f4')+c.astype('f4'))*.5
        blink=np.maximum(y-d,.0)
        high.append(float((blink>68.).mean()*100000.))
        sub.append(float((np.minimum(z,outrider)>25.).mean()*100000.))
        pops.append(int((np.minimum(z,outrider)>56.).sum()))
        sharp.append(float(np.abs(y-cv.GaussianBlur(y,(5,5),.81)).mean()))
    return dict(temporal_per_100k=round(float(np.mean(high)),2),isolated_per_100k=round(float(np.mean(sub)),2),
                isolated_strongest=max(pops),fine_detail=round(float(np.mean(sharp)),3))

def run(args):
    folder=HERE/args.name;folder.mkdir(exist_ok=True)
    master=Film(1920,args.samples)
    master.scorestage.water.contrast=args.ripple
    plate=Image.new('RGB',(1492,8*303+8),(8,9,10))
    pen=ImageDraw.Draw(plate)
    rows=[]
    for i,(tag,start,stop,x,y,line) in enumerate(CHECKS):
        for j,limit in enumerate((1,args.temporal)):
            buffers=[];slice_frames=[]
            for f in range(start,stop):
                budget(HERE)
                frame=master.frame(f/FPS,limit)
                crop=np.ascontiguousarray(frame[y:y+246,x:x+735])
                buf=cv.cvtColor(crop,cv.COLOR_RGB2GRAY)
                buffers.append(buf)
                slice_frames.append(crop[line-y])
                if f==(stop+start)//2:mid=crop.copy()
            measures=metrics(buffers)
            record=dict(region=tag,first=start,stop=stop,temporal=limit,**measures)
            rows.append(record)
            print(record,flush=True)
            px=8+j*740;py=8+i*303
            band=Image.fromarray(np.stack(slice_frames,axis=0)).resize((735,96),Image.Resampling.NEAREST)
            plate.paste(band,(px,py))
            plate.paste(Image.fromarray(mid[44:210]),(px,py+102))
            pen.text((px,py+275),f"{tag}    f{start} - {stop-1}     samples <= {limit}     {measures['temporal_per_100k']}     {measures['isolated_per_100k']}",(224,225,230))
        plate.save(folder/'comparison.png',compress_level=2)
        (folder/'comparison.json').write_text(json.dumps(rows,indent=2),'utf8')
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--samples',type=int,default=4)
    p.add_argument('--temporal',type=int,default=7)
    p.add_argument('--name',default='scan-c')
    p.add_argument('--ripple',type=float,default=1.)
    run(p.parse_args())
