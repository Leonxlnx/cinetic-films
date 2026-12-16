"""Compare fine silver highlights with and without contact and a focus pull."""
from cut import *
from dailies import Strip
from weave import Wire
from shimmer import metrics
import argparse,cv2 as cv,json,time
from PIL import ImageDraw
cv.setNumThreads(2)

FRAMES=[987,995,1003,1014,1027,1037,1049,1057,1067,1076,1085]
def trials(args):
    folder=HERE/args.name;folder.mkdir(exist_ok=True,parents=True)
    master=Film(1920,4)
    stage=master.scorestage
    choices=[Wire(master.lens,0),stage.wire]
    sheet=Image.new('RGB',(3*475+8,len(FRAMES)*294+8),(13,14,16))
    pen=ImageDraw.Draw(sheet)
    plate=Image.new('RGB',(3*478+8,7*264+8),(13,14,16))
    labels=ImageDraw.Draw(plate)
    rows=[]
    for j,key in enumerate(['Baseline','Strands','Oblique']):
        stage.wire=choices[min(1,j)]
        stage.needle=False
        stage.oblique=(j==2)
        start=time.monotonic()
        frames=sorted(set(FRAMES+list(range(984,1000))+list(range(1034,1052))))
        buffers=[];slices=[]
        for f in frames:
            budget(HERE)
            a=master.frame(f/60.,args.temporal)
            if f in FRAMES:
                x=8+j*475;y=8+FRAMES.index(f)*294
                pic=Image.fromarray(np.ascontiguousarray(a))
                sheet.paste(pic.resize((464,261),Image.Resampling.LANCZOS),(x,y))
                pen.text((x,y+263),f'{key}   f{f}   {f/60.:.3f}s',(200,202,206))
                if f in (987,1003,1027,1049,1067):
                    y=8+[987,1003,1027,1049,1067].index(f)*264
                    x=8+j*478
                    tile=pic.crop((725,414,1195,652))
                    plate.paste(tile,(x,y))
                    labels.text((x,y+239),f'{key}   f{f}   1 : 1',(208,210,215))
                if f in (995,1027,1037,1057):pic.save(folder/f'{key.lower()}-{f}.png',compress_level=2)
            if 984<=f<1000 or 1034<=f<1052:
                xx=595 if f<1000 else 592
                m=np.ascontiguousarray(a[388:634,xx:xx+735])
                buffers.append(cv.cvtColor(m,cv.COLOR_RGB2GRAY))
                slices.append(m[137 if f<1000 else 148,130:600])
            if f==999 or f==1051:
                measures=metrics(buffers)
                start_frame=984 if f==999 else 1034
                rows.append(dict(material=key,first=start_frame,last=f,**measures))
                y=8+(5 if f==999 else 6)*264
                x=8+j*478
                tile=Image.fromarray(np.stack(slices)).resize((470,220),Image.Resampling.NEAREST)
                plate.paste(tile,(x,y))
                labels.text((x,y+224),f"{key}    f{start_frame} – {f}   {measures['isolated_per_100k']}",(208,210,215))
                print(rows[-1],flush=True)
                slices=[];buffers=[]
        sheet.save(folder/'view.jpg',quality=96)
        plate.save(folder/'native.png',compress_level=2)
        (folder/'comparison.json').write_text(json.dumps(rows,indent=2),'utf8')
        print(key,len(frames),round(time.monotonic()-start,2),report(HERE),flush=True)

if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--name',default='strand-d')
    p.add_argument('--temporal',type=int,default=7)
    trials(p.parse_args())
