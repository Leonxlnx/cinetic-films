"""Additional clean editorial board and exact pixel checks after the review."""
from render import *
from dailies import Strip,decoded
from build import info
import argparse,cv2 as cv,json
cv.setNumThreads(2)

CHECKS=[
     6, 82, 124, 167, 229, 267, 329, 401,
     425, 430, 431, 489, 570, 610, 623, 644,
     658, 676, 677, 713, 765, 818, 902, 953,
     984,1000,1036,1068,1097,1118,1146,1204,
    1258,1329,1372,1401,1413,1443,1491,1575,
    1643,1699,1746,1776,1835,1877,1916,1965,
    1998,2048,2146,2183,2202,2215,2216,2277,
    2307,2326,2342,2388,2398,2404,2444,2552]
def sample(path,frames,width):
    h=width*9//16
    sequence='+'.join(f'eq(n\\,{n})' for n in frames)
    convert=f'select={sequence},scale={width}:{h}:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=pc,format=rgb24'
    cmd=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','2','-i',str(path),'-an',
         '-vf',convert,'-fps_mode','passthrough','-frames:v',str(len(frames)),'-threads','2','-f','rawvideo','-pix_fmt','rgb24','pipe:1']
    proc=sp.Popen(cmd,stdout=sp.PIPE)
    try:
        for i in frames:
            budget(HERE)
            pixels=proc.stdout.read(width*h*3)
            if len(pixels)!=width*h*3:raise IOError((path,i,len(pixels)))
            yield i,np.frombuffer(pixels,np.uint8).reshape((h,width,3))
    finally:
        proc.stdout.close()
        if proc.wait():raise RuntimeError('sample decode failed')

def boards(path,folder):
    w=400;h=w*9//16
    strip=Strip('editorial',CHECKS,w,6)
    selected=[6,82,167,267,329,425,431,489,610,644,676,677,765,818,953,1000,1036,1097,
              1146,1258,1372,1401,1491,1575,1643,1746,1835,1877,1916,2048,2183,2216,2277,2342,2404,2552]
    overview=Image.new('RGB',(6*(w+6)+6,6*(h+6)+6),(12,13,16))
    for k,a in sample(path,CHECKS,w):
        strip.add(k,a)
        if k not in selected:continue
        i=selected.index(k)
        overview.paste(Image.fromarray(a),(6+(w+6)*(i%6),6+(h+6)*(i//6)))
    strip.sheet.save(folder/'editorial.jpg',quality=96,subsampling=0)
    overview.save(folder/'overview.jpg',quality=96,subsampling=0)
    overview.resize((1572,891),Image.Resampling.LANCZOS).save(folder/'thumbnail.jpg',quality=95)
def closure(folder):
    film=Film(1920,4)
    start=2391;end=2414
    path=folder/'detent.mp4'
    opts=argparse.Namespace(out=str(path),first=start,stop=end,crf=14,temporal=7,sound='monitor.wav',stride=1)
    render(film,opts)
    print(info(path),flush=True)
    views=Strip('detent',range(2394,2410),380,4,box=(770,248,1150,501))
    contact=Strip('inner-lip',range(8),512,2,h=186)
    rays=Strip('inner-wall',range(4),614,2,h=373)
    light=[]
    for j,k in enumerate([2326,2342]):
        budget(HERE)
        f=film.frame(k/60.,7)
        old=np.asarray(Image.open(HERE/'dock-g'/f'f{k}.png').convert('RGB'))
        rays.add(j*2,old[93:466,669:1283]);rays.add(j*2+1,f[93:466,669:1283])
        Image.fromarray(np.ascontiguousarray(f)).save(folder/f'f{k}.png',compress_level=2)
    for i,a in decoded(path):
        k=start+i
        views.add(k,a)
        if k not in [2402,2403,2404,2405]:continue
        Image.fromarray(a).save(folder/f'f{k}.png',compress_level=2)
        old=np.asarray(Image.open(HERE/'dock-g'/f'f{k}.png').convert('RGB'))
        contact.add((k-2402)*2,old[330:516,704:1216]);contact.add((k-2402)*2+1,a[330:516,704:1216])
        for stage,im in [('earlier',old),('new',a)]:
            v=im[427:434,930:995,1]
            margin=im[434:455,840:1080,1]
            light.append(dict(stage=stage,frame=k,hinge_high=int(v.max()),lip_high=int(margin.max()),lip_low=int(margin.min())))
    for s,frames in [(rays,[2326,2342]),(contact,[2402,2403,2404,2405])]:
        for j,k in enumerate(frames):
            for i,stage in enumerate(['earlier','revised']):
                x=6+(s.width+6)*i;y=6+(s.h+24)*j+s.h
                s.pen.rectangle((x,y,x+s.width,y+22),(12,13,16))
                s.pen.text((x+1,y+3),f'f{k}     '+stage,fill=(207,211,219))
    for p in (views,contact,rays):p.save(folder)
    (folder/'inner-lip.json').write_text(json.dumps(light,indent=2),'utf8')
    print(light,flush=True)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--proof',default='audit-d')
    p.add_argument('--name',default='draft-d')
    p.add_argument('--closure',action='store_true')
    p.add_argument('--detail-only',action='store_true')
    args=p.parse_args()
    folder=HERE/args.proof;folder.mkdir(exist_ok=True,parents=True)
    if not args.detail_only:boards(HERE/(args.name+'.mp4'),folder)
    if args.closure:closure(folder)
