"""Read the displayed RGB frames once, then audit cuts and phone-scale contrast."""
import argparse,json,subprocess as sp,sys,hashlib
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from paths import *
KEYS=(
[0,12,30,51,66,79,106,122,137,156,187,209],
[226,240,254,271,282,308,329,353,378,401,419,439],
[446,464,478,516,533,546,554,571,594,606,614,623],
[633,643,656,670,685,699,711,724,740,753,765,781],
[790,814,836,852,881,913,934,955,988,1001,1015,1029],
[1043,1063,1085,1104,1137,1159,1171,1193,1204,1228,1247,1253],
[1256,1263,1277,1289,1298,1307,1315,1327,1354,1408,1434,1450],
[1462,1478,1492,1516,1544,1570,1594,1601,1616,1627,1638,1650],
[1659,1667,1679,1691,1707,1718,1733,1747,1758,1774,1791,1799],
[1800,1810,1824,1842,1861,1889,1903,1917,1930,1941,1953,1967],
[1972,1984,1999,2025,2069,2070,2085,2096,2103,2116,2141,2170],
[2181,2197,2205,2216,2228,2237,2246,2258,2269,2280,2294,2314],
[2327,2339,2353,2377,2403,2418,2430,2445,2457,2469,2481,2496],
[2508,2516,2526,2534,2542,2557,2575,2601,2633,2639,2661,2699])
def put(board,i,n,image,w,frame):
    h=w*9//16
    if image.shape[1]!=w:image=cv.resize(image,(w,h),interpolation=cv.INTER_AREA)
    y=(h+16)*(i//n);x=w*(i%n)
    board[y:y+h,x:x+w]=image
    cv.putText(board,str(frame),(x+3,y+h+12),cv.FONT_HERSHEY_DUPLEX,.36,(210,183,161),1,cv.LINE_AA)
def write(path,image):
    cv.imwrite(str(path),image,[cv.IMWRITE_JPEG_QUALITY,96,cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
def runs(nums):
    a=[]
    for i in nums:
        if len(a) and i==a[-1][1]+1:a[-1][1]=i
        else:a.append([i,i])
    return sorted(a,key=lambda p:p[0]-p[1])
def scan(path,tag):
    folder=F/tag
    folder.mkdir(exist_ok=True,parents=True)
    byframe={f:(j,k) for j,group in enumerate(KEYS) for k,f in enumerate(group)}
    strip=np.full((12*(121+16),6*216,3),20,np.uint8)
    w=384;h=216
    command=['ffmpeg','-hide_banner','-v','error','-xerror','-threads','2','-filter_threads','2',
        '-i',str(path),'-an','-vf',f'scale={w}:{h}:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=full,format=bgr24',
        '-fps_mode','passthrough','-pix_fmt','bgr24','-threads:v','1','-f','rawvideo','-']
    pr=sp.Popen(command,stdout=sp.PIPE)
    i=0
    data=[]
    indices={round(f):j for j,f in enumerate(np.linspace(0,2699,72))}
    past=None
    while True:
        if i%48==0:guard.budget(ROOT)
        raw=pr.stdout.read(w*h*3)
        if not raw:break
        x=np.frombuffer(raw,'u1').reshape(h,w,3)
        y=cv.cvtColor(x,cv.COLOR_BGR2GRAY)
        luma,av=cv.meanStdDev(y)
        hi=np.count_nonzero(y>=247)
        lo=np.count_nonzero(y<=9)
        sat=np.count_nonzero(np.any(x>=251,axis=2))
        d=cv.absdiff(x,past) if past is not None else np.zeros_like(x)
        delta=float(np.mean(cv.mean(d)[:3]))
        m=np.max(d,axis=2)
        data.append([i,delta,float(luma[0,0]),float(av[0,0]),hi/y.size,lo/y.size,sat/y.size,int(np.max(m)),np.count_nonzero(m>=4)/y.size])
        past=x.copy()
        if i in indices:put(strip,indices[i],6,x,216,i)
        if i in byframe:
            j,k=byframe[i]
            if k==0:board=np.full((3*(h+16),w*4,3),20,np.uint8)
            put(board,k,4,x,w,i)
            if k==11:write(folder/f'{j+1:02}.jpg',board)
        i+=1
    if pr.wait() or i!=2700:raise ValueError((path,i))
    write(F/f'{tag}-overview.jpg',strip)
    a=np.asarray(data)
    np.savetxt(folder/'curve.csv',a,delimiter=',',header='frame,delta,luma,contrast,hot,black,clipped,maxdiff,change',fmt='%.5f',comments='')
    def top(col,n=15,end=2700):
        v=np.argsort(-a[:end,col])[:n]
        return [[int(k),float(round(a[k,col],3))] for k in v]
    dup=np.flatnonzero(a[1:,7]==0)+1
    tiny=np.flatnonzero(a[1:,1]<=.05)+1
    report=dict(count=i,largest=top(1),bright=top(2,5),channel_clip=top(6,5),
                duplicates=runs(dup.tolist())[:12],low_motion=runs(tiny.tolist())[:12],
                max_step_start_shot=[float(round(x,2)) for x in a[2070:2073,1]])
    (folder/'summary.json').write_text(json.dumps(report,indent=2))
    print(report)
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--path',default='cache/preview.mp4')
    a.add_argument('--tag',default='preview')
    args=a.parse_args()
    scan(ROOT/args.path,args.tag)

