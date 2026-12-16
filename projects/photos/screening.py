"""Read the actual delivered frames, EBU meter and stereo take matches.

The boards here are internal annotated QA for spotting motion, color and crop
problems. Only poster() exports a public frame, directly from the final mux.
"""
from optics import *
from conform import *
import itertools, subprocess as sp
from collections import defaultdict
import cv2
cv2.setNumThreads(1)
SCREENS={
    'a':[0,9,25,40,52,61,65,68,73,78,83,90,95,107,112,118,123,128,134,147,157,166,171,177,188,194,203,220,227,240],
    'b':[242,251,260,264,271,277,286,308,325,342,360,368,374,378,382,389,391,400,410,421,433,445,464,476,484,488,493,505,521,543],
    'c':[548,553,560,568,576,590,607,630,634,642,652,661,667,675,688,711,741,769,797,815,821,826,831,838,845,851,866,892,907,921],
    'd':[922,928,939,945,959,968,977,982,991,995,1000,1007,1014,1020,1028,1038,1048,1060,1073,1088,1093,1099,1106,1115,1130,1154,1160,1166,1173,1180],
    'e':[1187,1196,1204,1219,1232,1253,1267,1284,1288,1296,1302,1309,1320,1331,1346,1366,1374,1386,1394,1406,1414,1423,1438,1451,1464,1481,1487,1492,1499,1507],
    'f':[1516,1528,1541,1565,1587,1596,1602,1609,1617,1626,1641,1649,1657,1667,1677,1687,1693,1700,1701,1707,1715,1722,1727,1733,1739,1742,1743,1760,1777,1796],
    'g':[1807,1808,1818,1823,1824,1837,1858,1872,1873,1893,1920,1938,1939,1949,1971,1972,1990,2024,2036,2037,2069,2070,2107,2150,2167,2168,2200,2228,2241,2250],
    'h':[2257,2266,2282,2299,2304,2312,2320,2329,2339,2352,2364,2368,2369,2375,2381,2387,2394,2406,2422,2430,2443,2464,2495,2514,2528,2534,2542,2557,2600,2699]
}
POSTER=40

def blocks(rows,cond):
    out=[]
    for f,group in itertools.groupby(enumerate(rows),lambda r: cond(r[1])):
        if not f:continue
        indexes=[i for i,k in group]
        out.append((indexes[0],indexes[-1]))
    return out

def write_sheets(frames,code,width=384):
    h=width*9//16
    for key,order in SCREENS.items():
        rows=[]
        for start in range(0,len(order),5):
            imgs=[]
            for j in order[start:start+5]:
                img=np.full((h+22,width+6,3),23,np.uint8)
                img[:h,:width]=frames[j]
                cv2.putText(img,f'{j:04}   {j//60:02}.{j%60:02}',(4,h+16),cv2.FONT_HERSHEY_DUPLEX,.46,(230,230,230),1,cv2.LINE_AA)
                imgs.append(img)
            rows.append(np.concatenate(imgs,axis=1))
        cv2.imwrite(str(PROOF/f'{code}-{key}.jpg'),np.concatenate(rows),[cv2.IMWRITE_JPEG_QUALITY,96])

def frames(movie,code='rough',width=384):
    height=width*9//16
    nbytes=width*height*3
    scale=f'scale={width}:{height}:flags=area+accurate_rnd+full_chroma_int:in_color_matrix=bt709:in_range=tv:out_range=full'
    cmd=['ffmpeg','-v','error','-nostdin','-xerror','-threads','1','-filter_threads','1','-i',str(movie),'-map','0:v:0','-an','-sn','-vf',scale,'-threads','1','-pix_fmt','bgr24','-f','rawvideo','-fps_mode','passthrough','pipe:1']
    query=set(itertools.chain(*SCREENS.values()))
    got={}
    deltas=[]
    contrast=[]
    mean=[]
    prev=None
    with sp.Popen(cmd,stdout=sp.PIPE,bufsize=nbytes) as ff:
        for i in range(2700):
            if i%180==0:guard.budget(ROOT)
            q=ff.stdout.read(nbytes)
            if len(q)!=nbytes:raise RuntimeError(('Frame decode stopped',i,len(q)))
            image=np.frombuffer(q,np.uint8).reshape((height,width,3))
            if i in query:got[i]=image
            lum=cv2.cvtColor(image,cv2.COLOR_BGR2GRAY)
            avg,std=cv2.meanStdDev(lum)
            contrast.append(round(float(std[0,0]),4));mean.append(round(float(avg[0,0]),4))
            deltas.append(round(cv2.mean(cv2.absdiff(lum,prev))[0],4) if prev is not None else -1.)
            prev=lum
        assert not ff.stdout.read(1)
        assert not ff.wait()
    write_sheets(got,code,width)
    change=sorted(range(len(deltas)),key=deltas.__getitem__,reverse=True)
    stills=[(a,b) for a,b in blocks(deltas,lambda d:0<=d<.07) if b-a>8]
    bright=blocks(mean,lambda d:d>250 or d<5)
    empty=blocks(contrast,lambda d:d<5)
    report={'frames':len(deltas),'mean_absolute_luma_change':deltas,'luma_mean':mean,'luma_std':contrast,
            'low_change_10_frames':stills,'brightness_events':bright,'blank':empty,'strongest_changes':change[:40]}
    print('Holds:',stills,'extremes:',bright,'low contrast:',empty)
    print('Most pronounced changes',[(j,deltas[j]) for j in change[:25]])
    dump(PROOF/f'{code}-motion.json',report)
    return report

def poster(movie,index=POSTER,path=ROOT/'poster.jpg'):
    filt=f'select=eq(n\\,{index}),scale=in_color_matrix=bt709:out_color_matrix=bt601:in_range=tv:out_range=full:flags=accurate_rnd+full_chroma_int,format=yuvj444p'
    tmp=path.with_suffix('.part.jpg')
    sp.run(['ffmpeg','-v','error','-xerror','-nostdin','-y','-threads','1','-filter_threads','1','-i',str(movie),'-an','-sn','-vf',filt,'-threads','1','-frames:v','1','-q:v','1','-update','1',str(tmp)],check=True)
    assert cv2.imread(str(tmp)).shape==(1080,1920,3)
    tmp.replace(path)
    print('Poster frame',index,digest(path))

if __name__=='__main__':
    name=(sys.argv[1:] or ['rough'])[0]
    movie=FINAL if name=='final' else PROOF/(name+'.mp4')
    output,results=check(movie,name,native=name=='final',listen=True)
    motion=frames(movie,name)
    assert not motion['blank']
    if name=='final':
        dump(ROOT/'matches.json',results)
        poster(movie)

