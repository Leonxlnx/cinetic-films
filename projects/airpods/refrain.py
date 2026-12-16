"""One uninterrupted full-HD alternative from the receding tide into the case.

The second movie compares it to the first approved thread version at 360p
with exact master timing and a common AAC track. Emphasize sightlines over
brightness when choosing. The original film is always on the left.
"""
from render import *
from dailies import Strip,decoded
from build import info
from scoreglass import Glass
import argparse,json,cv2 as cv
cv.setNumThreads(2)

def comparison(source,path,first,count,w=640):
    original=HERE/'draft-c.mp4'
    h=w*9//16
    f=f'[0:v]scale={w}:{h}:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,setsar=1[a];'
    f+=f'[1:v]scale={w}:{h}:in_color_matrix=bt709:out_color_matrix=bt709:in_range=tv:out_range=tv,setsar=1[b];'
    f+='[a][b]hstack=inputs=2:shortest=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709[out]'
    cmd=['ffmpeg','-nostdin','-v','error','-y','-threads','2','-filter_threads','2','-filter_complex_threads','2',
         '-ss',str(first/FPS),'-i',str(original),'-threads','2','-i',str(source),
         '-filter_complex',f,'-map','[out]','-map','1:a','-c:a','copy','-codec:v','libx264','-preset','fast',
         '-threads','5','-crf','14','-t',str(count/FPS),'-movflags','+faststart',str(path)]
    sp.run(cmd,check=True)
    print(info(path),flush=True)

def adjust(film,phase):
    stage=film.scorestage
    if stage.glass is None:stage.glass=Glass(film.lens)
    glass=stage.glass
    glass.style=2
    glass.axis=.74
    glass.scale=.72
    glass.phase=phase
    glass.gain=.93
    film.lens.bokeh_depth=True
    film.pods.vehicle_gain=1.04

def exposures(path,folder,first):
    frames=[1663,1689,1714,1722,1736,1762,1792,1808,1835,1848,1860,1877,1891,1902,1911,1921,
            1930,1944,1959,1979,1997,2022,2065,2116,2141,2170,2186,2208,2215,2216,2220,2239]
    plates=[Strip('transfer',frames[:16],360,4),Strip('reveal',frames[16:],360,4),
            Strip('unwind',range(1860,1940,4),290,5),
            Strip('crest',range(1716,1732),324,4),
            Strip('crystal',range(1810,1890,5),380,4,box=(740,414,1120,726))]
    gray=None;deltas=[];measure=[]
    for j,rgb in decoded(path):
        k=first+j
        for plate in plates:
            plate.add(k,rgb)
        if k in [1695,1718,1734,1770,1794,1835,1858,1887,1903,1916,1960,1998,2072,2183,2215,2216]:
            Image.fromarray(rgb).save(folder/f'f{k}.png',compress_level=2)
        a=cv.resize(cv.cvtColor(rgb,cv.COLOR_RGB2GRAY),(384,216),interpolation=cv.INTER_AREA)
        if gray is not None:deltas.append([k,round(float(cv.absdiff(a,gray).mean()),4)])
        gray=a
    for plate in plates:plate.save(folder)
    (folder/'delta.json').write_text(json.dumps(deltas,indent=2),'utf8')
    print('Strong changes',sorted(deltas,key=lambda a:a[-1],reverse=True)[:12],flush=True)

def run(args):
    folder=HERE/args.name;folder.mkdir(exist_ok=True,parents=True)
    first,stop=1648,2242
    movie=folder/'material.mp4'
    if not args.only_proofs:
        camera=Film(1920,4)
        adjust(camera,args.phase)
        options=argparse.Namespace(out=str(movie),first=first,stop=stop,
            crf=14,temporal=7,sound='monitor.wav',stride=1)
        render(camera,options)
    print(info(movie),flush=True)
    comparison(movie,folder/'side-by-side.mp4',first,stop-first)
    exposures(movie,folder,first)
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('--phase',type=float,default=-.94)
    p.add_argument('--name',default='refrain-f')
    p.add_argument('--only-proofs',action='store_true')
    run(p.parse_args())
