"""Production-length macro entry, reconstructed weave and portal inspection."""
from render import *
from dailies import Strip,decoded
from shimmer import metrics
import json,cv2 as cv
cv.setNumThreads(2)

def test(master,folder,first=956,stop=1130):
    options=argparse.Namespace(out=str(folder/'through-port.mp4'),first=first,stop=stop,
        crf=14,temporal=7,sound='monitor.wav',stride=1)
    render(master,options)
    samples=[959,967,976,980,984,990,1002,1016,1030,1045,1058,1060,1064,1076,1085,1092,1097,1102,1107,1113,1121]
    plates=[Strip('through-port',samples,414,3),
            Strip('entry-detail',list(range(981,989))+[992,995,999,1003],472,3,(724,370,1196,668)),
            Strip('exit-detail',list(range(1084,1108,2)),452,3,(734,391,1186,710))]
    checks=[];selected=[];bands=[];results=[]
    for i,a in decoded(options.out):
        f=first+i
        for strip in plates:strip.add(f,a)
        if f in (985,1003,1027,1037,1049,1057,1067,1084,1096,1105):
            Image.fromarray(a).save(folder/f'f{f}.png',compress_level=2)
        if 984<=f<1000 or 1034<=f<1052:
            x=595 if f<1000 else 592
            m=np.ascontiguousarray(a[388:634,x:x+735])
            checks.append(cv.cvtColor(m,cv.COLOR_RGB2GRAY))
            selected.append(m[137 if f<1000 else 148])
            if f in (999,1051):
                bands.append(Image.fromarray(np.stack(selected)).resize((735,127),Image.Resampling.NEAREST))
                bands.append(Image.fromarray(m[28:217]))
                results.append(dict(last=f,**metrics(checks)))
                checks=[];selected=[]
    for plate in plates:plate.save(folder)
    sheet=Image.new('RGB',(743,654),(12,13,16));y=4
    for pic in bands:
        sheet.paste(pic,(4,y));y+=pic.height+4
    sheet.save(folder/'strands.png',compress_level=2)
    (folder/'strands.json').write_text(json.dumps(results,indent=2),'utf8')
    print(results,flush=True)
if __name__=='__main__':
    folder=HERE/'lens-e';folder.mkdir(exist_ok=True,parents=True)
    master=Film(1920,4)
    test(master,folder)
