"""How the film holds together at full size and exposure, indexed by absolute frame."""
from pathlib import Path
import sys,time,json,math,shutil
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from film import *
from edition import sha
from proof import board,decode
CHECK=(0,8,14,39,47,63,76,108,124,134,142,151,162,200,248,263,275,287,312,328,336,347,380,411,434,448,460,472,482,484,486,490,498,509,532,560,568,576,616,659,664,671,698,722,735,759,817,824,842,868,889,897,921,940,947,952,958,964,966,968,971,975,978,981,988,1005,1008,1025,1058,1073,1118,1128,1146,1151,1157,1162,1167,1173,1184,1216,1257,1282,1311,1326,1331,1340,1344,1349,1353,1359,1368,1398,1424,1439,1444,1450,1467,1487,1488,1509,1527,1536,1556,1565,1570,1576,1584,1591,1595,1603,1617,1634,1669,1682,1706,1734,1740,1747,1752,1764,1778,1785,1804,1816,1829,1849,1879,1894,1899,1902,1905,1912,1919,1920,1925,1934,1948,1976,1987,1998,2017,2028,2046,2061,2087,2088,2102,2108,2114,2121,2128,2134,2144,2175,2202,2238,2257,*range(2264,2277),2285,2293,2304,2325,2355,2374,2389,2398,2406,2417,2429,2443,2455,2473,2591)
REFERENCE=(47,134,142,275,328,448,482,484,486,498,568,664,824,964,966,968,971,975,978,981,988,1128,1151,1157,1162,1331,1344,1353,1444,1536,1556,1576,1584,1706,1747,1905,1925,1976,2108,2114,2272,2274,2406)
CHAPTER=[0,128,434,535,868,941,1008,1107,1183,1385,1488,1673,1780,1920,2088,2355,2454,2592]
def per_group(frame):return np.searchsorted(CHAPTER,frame,side='right')-1
def dev(a,b):
    d=cv.absdiff(a,b)
    luma=cv.cvtColor(d,cv.COLOR_RGB2GRAY)
    bins=np.bincount(luma.reshape(-1),minlength=256)
    high=int(np.argmax(np.cumsum(bins)>luma.size*.995))
    s=cv.boxFilter(luma,-1,(32,32))
    _,maxdev,_,(x,y)=cv.minMaxLoc(s)
    return dict(mean=round(cv.mean(luma)[0],4),p995=high,worst_32=int(maxdev),x=x,y=y)
def pair(a,b,x,y):
    low=max(0,min(a.shape[0]-224,y-112))
    left=max(0,min(a.shape[1]-416,x-208))
    g=np.s_[low:low+224,left:left+416]
    huge=np.minimum(cv.absdiff(a[g],b[g]).astype('int16')*5,255).astype('uint8')
    return np.hstack((a[g],b[g],huge))
def benchmark(folder,ids,reference):
    folder.mkdir()
    manifest={f.name:sha(f) for f in root.iterdir() if f.suffix in ('.vert','.glsl','.frag','.py')}
    (folder/'files.json').write_text(json.dumps(manifest,indent=2))
    t0=time.monotonic()
    stage=Movie(1920,2)
    startup=round(time.monotonic()-t0,3)
    print('startup',startup,guard.report(PROJECT),flush=True)
    stats={}
    estimates=[]
    film=folder/'scrub.mp4'
    vf='vflip,scale=out_color_matrix=bt709:out_range=tv,setsar=1,format=yuv420p,setparams=range=tv:color_primaries=bt709:color_trc=bt709:colorspace=bt709'
    cmd=['ffmpeg','-hide_banner','-v','error','-n','-f','rawvideo','-pix_fmt','rgb24','-s','1920x1080','-r',str(FPS),
         '-i','pipe:0','-an','-filter_threads','2','-vf',vf,'-c:v','libx264','-preset','fast','-threads','4','-crf','15',
         '-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-movflags','+faststart',str(film)]
    out=sp.Popen(cmd,stdin=sp.PIPE)
    tiles=[]
    try:
        for i,k in enumerate(ids):
            t=k/FPS
            n=sample_count(t,2)
            tic=time.monotonic()
            data=stage.image(t)
            raw=np.frombuffer(data,np.uint8).reshape((1080,1920,3))[::-1].copy()
            out.stdin.write(data)
            elapsed=round(time.monotonic()-tic,4)
            time.sleep(min(.022,elapsed*.09))
            info={'samples':n,'seconds':elapsed}
            encode(folder/f'{k}.png',raw)
            if k in reference:
                m=max(21,3*n+1)
                ref=stage.still(t,m)
                info['ref_samples']=m
                d=info['shutter']=dev(raw,ref)
                crop=pair(raw,ref,d['x'],d['y'])
                tiles.append((k,d['worst_32'],crop))
                extra=np.zeros((24,1248,3),np.uint8)
                cv.putText(extra,f'{k} frame  |  {n} samples                                              {m} samples                                          difference x5',(7,17),0,.45,(200,220,210),1,16)
                tiles[-1]=(k,d['worst_32'],np.vstack((extra,crop)))
                encode(folder/f'd{k}.png',tiles[-1][2])
            stats[str(k)]=info
            if (i+1)%12==0 or i in (0,len(ids)-1):
                print(k,round(time.monotonic()-t0,2),'s',info,guard.report(PROJECT),flush=True)
                (folder/'progress.json').write_text(json.dumps(stats))
    finally:
        out.stdin.close()
        if out.wait():raise IOError('encoder')
    stage.close()
    for j in range(len(CHAPTER)-1):
        a,b=CHAPTER[j:j+2]
        sec=[stats[str(i)]['seconds']/stats[str(i)]['samples'] for i in ids if a<=i<b]
        if not sec:continue
        samples_total=sum(sample_count(i/FPS,2) for i in range(a,b))
        per_sample=float(np.median(sec))
        expected=round((per_sample*samples_total)*1.09,2)
        estimates.append(dict(first=a,last=b-1,samples=samples_total,n=len(sec),seconds=expected,msec=round(per_sample*1000.,2)))
    print('Project',sum(x['seconds'] for x in estimates), estimates,flush=True)
    for j in range(0,len(tiles),6):
        group=sorted(tiles,key=lambda item:-item[1])[j:j+6]
        encode(folder/f'largest{j//6}.jpg',np.vstack([v[2] for v in group]),98)
    vf='scale=1920:1080:in_color_matrix=bt709:in_range=tv:out_range=pc:flags=lanczos+accurate_rnd,format=rgb24'
    cmd=['ffmpeg','-hide_banner','-v','error','-threads','2','-i',str(film),'-an','-sn','-filter_threads','1',
         '-vf',vf,'-fps_mode','passthrough','-threads','1','-f','rawvideo','pipe:1']
    p=sp.Popen(cmd,stdout=sp.PIPE)
    seq=[None]*2592
    try:
        for k in ids:
            guard.budget(PROJECT)
            d=p.stdout.read(1920*1080*3)
            if len(d)!=1920*1080*3:raise IOError('decoder')
            rec=np.frombuffer(d,np.uint8).reshape((1080,1920,3))
            orig=cv.imread(str(folder/f'{k}.png'))[:,:,::-1].copy()
            e=stats[str(k)]['compression']=dev(orig,rec)
            seq[k]=cv.resize(rec,(416,234),interpolation=cv.INTER_AREA)
            if k in (47,142,1576,1905,1987,2272,2406):
                encode(folder/f'codec{k}.png',pair(orig,rec,e['x'],e['y']))
    finally:
        p.stdout.close()
        if p.wait():raise IOError('decode')
    for j in range(0,len(ids),12):encode(folder/f'phone{j//12:02}.jpg',board(seq,ids[j:j+12],3,416),97)
    (folder/'report.json').write_text(json.dumps(dict(startup_s=startup,costs=estimates,frames=stats),indent=2))
    print('DONE',round(time.monotonic()-t0,3),flush=True)
if __name__=='__main__':
    a=ArgumentParser()
    a.add_argument('stem')
    a.add_argument('-f',type=int,nargs='+')
    a.add_argument('-r',type=int,nargs='+')
    p=a.parse_args()
    benchmark(S/p.stem,p.f or CHECK,p.r or REFERENCE)
