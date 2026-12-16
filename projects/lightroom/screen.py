"""One-pass Rec.709 decode for framing and motion at a 384-pixel gate."""
from device import *
import subprocess as sp
FIRST=[0,12,25,48,90,137,148,153,163,175,196,209,234,281,332,349,356,369,382,389,402,430,464,478,486,501,518,539,555,609,647,683,701,732,753,772,807,842,868,884]
MID=[902,914,931,951,968,989,1002,1027,1065,1091,1104,1112,1120,1131,1140,1164,1180,1207,1224,1245,1262,1274,1289,1306,1331,1347,1364,1386,1400,1431,1452,1468,1470,1476,1489,1507,1525,1547,1554,1567]
SECOND=[1574,1582,1591,1604,1613,1617,1626,1642,1650,1658,1676,1685,1698,1716,1739,1757,1772,1783,1797,1801,1818,1839,1862,1888,1912,1951,1978,1990,2004,2022,2042,2057,2069,2084,2093,2109,2121,2134,2144,2156]
END=[2161,2169,2177,2192,2206,2221,2238,2259,2290,2303,2317,2333,2361,2390,2399,2401,2406,2410,2414,2416,2418,2420,2423,2429,2436,2450,2463,2477,2491,2515,2537,2577,2609,2639]
GAP=list(range(1098,1146,2))
HAND=[q+r for q in (145,339,869,960,1161,1470,1800,2400) for r in (-3,-1,0,1,3)]
def one(name,w=384):
    src=ROOT/(name+'.mp4')
    out=ROOT/'research'/name;out.mkdir(exist_ok=True,parents=True)
    sections={'first':FIRST,'mid':MID,'second':SECOND,'end':END,'tip':GAP,'seams':HAND}
    keys=set(q for row in sections.values() for q in row)
    h=w*9//16
    filt=f'scale={w}:{h}:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=pc'
    p=sp.Popen(['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','1','-i',str(src),'-an','-vf',filt,'-pix_fmt','rgb24','-f','rawvideo','-'],stdout=sp.PIPE)
    past=None;row=[];photos={};k=0
    while True:
        budget(ROOT)
        data=p.stdout.read(w*h*3)
        if not data:break
        pic=np.frombuffer(data,'u1').reshape(h,w,3)
        small=cv.cvtColor(pic,cv.COLOR_RGB2GRAY)
        if past is not None:
            err=cv.absdiff(small,past)
            major=int(np.count_nonzero(err>11))
            row.append(dict(frame=k,avg=round(float(err.mean()),4),peak=int(err.max()),active=major,lum=round(float(small.mean()),3)))
        if k in keys:photos[k]=Image.fromarray(pic)
        k+=1;past=small
    if p.wait()!=0:raise ValueError('Decode failed')
    print(k,'decoded',sum(r['avg']==0 for r in row),'copies',flush=True)
    print('Highest',sorted(row,key=lambda r:-r['avg'])[:5])
    print('Lowest',sorted(row,key=lambda r:r['avg'])[:5])
    (out/'movement.json').write_text(json.dumps(row,indent=2),'utf8')
    for section,frames in sections.items():
        width,count=(360,4) if section=='tip' else (266,5)
        height=width*9//16
        layout=Image.new('RGB',(count*(width+4)-4,ceil(len(frames)/count)*(height+19)),(13,16,19))
        pen=ImageDraw.Draw(layout)
        for i,k in enumerate(frames):
            if k not in photos:continue
            x=i%count*(width+4);y=i//count*(height+19)
            layout.paste(photos[k].resize((width,height),Image.Resampling.LANCZOS),(x,y))
            pen.text((x+3,y+height+2),f'{k}     {k/60.:.3f}',(180,194,218))
        layout.save(out/(section+'.jpg'),quality=96,subsampling=0)
if __name__=='__main__':
    one(sys.argv[1])
    if len(sys.argv)>2:
        from tracking import run
        run('tracking-'+sys.argv[1],start=62,end=191)
