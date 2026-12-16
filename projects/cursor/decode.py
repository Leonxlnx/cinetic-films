"""Strict sequential decode, selected full-resolution seeks and review boards.

The master is encoded from the native camera. These checks touch only the
delivered stream. Board scales are for private inspection. The poster uses
a separate explicitly color-managed conversion of one full decoded frame.
"""
from picture import *
from movie import cv,store_picture
from collections import defaultdict,Counter
import re
POSTER=2056
def trace_vui(p):
    cmd=['ffmpeg.exe','-hide_banner','-nostdin','-nostats','-loglevel','info','-threads','1',
         '-i',str(p),'-map','0:v:0','-an','-c:v','copy','-bsf:v','trace_headers','-frames:v','1',
         '-f','null','NUL']
    proc=subprocess.run(cmd,capture_output=True,creationflags=NO_WINDOW)
    data=proc.stderr.decode('utf-8',errors='replace')
    require(proc.returncode==0,data[-1000:])
    keys={'colour_primaries':1,'transfer_characteristics':1,'matrix_coefficients':1,
          'video_full_range_flag':0,'colour_description_present_flag':1,'frame_mbs_only_flag':1}
    out={}
    for k,target in keys.items():
        matches=[int(x) for x in re.findall(r'\b'+k+r'\b[^=\r\n]*=\s*(\d+)',data)]
        require(matches and set(matches)=={target},(k,target,matches,data[-600:]))
        out[k]=matches[0]
    return out
def frame_hash(raw):
    return hashlib.sha256(bytes_of(raw)).hexdigest()
def decode_one(p,start=None):
    before=('-ss',f'{start/FPS:.9f}') if start else ()
    return ff('-v','error','-err_detect','explode',*before,'-i',p,'-an','-map','0:v:0',
              '-frames:v','1','-pix_fmt','yuv420p','-fps_mode','passthrough',
              '-threads','1','-f','rawvideo','pipe:1')
def check_seeks(seg,original):
    obs=[]
    for a,b in seg.chapters:
        expected=original[a]
        k1=hashlib.sha256(decode_one(seg.chapter(a,b))).hexdigest()
        k2=hashlib.sha256(decode_one(seg.target,a-seg.bounds[0])).hexdigest()
        require(k1==expected and k2==expected,('seek',a,expected,k1,k2))
        obs.append(dict(frame=a,chapter_matches=True,seek_matches=True,raw420=expected))
        pulse()
    return obs
def poster(raw,seg,p):
    # A full frame from the actual YUV stream. Explicitly expand limited
    # Rec.709 to full-range BGR, then save an ordinary full-range JPEG.
    raw_bgr=command(['ffmpeg.exe','-hide_banner','-nostdin','-loglevel','error','-xerror',
        '-threads','1','-filter_threads','1','-f','rawvideo','-pixel_format','yuv420p',
        '-video_size',f'{seg.width}x{seg.height}','-framerate','60','-i','pipe:0',
        '-frames:v','1','-vf','scale=iw:ih:in_range=tv:out_range=pc:in_color_matrix=bt709:'
        'flags=accurate_rnd+full_chroma_int+full_chroma_inp,format=bgr24',
        '-pix_fmt','bgr24','-threads','1','-f','rawvideo','pipe:1'],bytes_of(raw))
    source=np.frombuffer(raw_bgr,'u1').reshape(seg.height,seg.width,3)
    params=[cv.IMWRITE_JPEG_QUALITY,97]
    if hasattr(cv,'IMWRITE_JPEG_SAMPLING_FACTOR_444'):
        params.extend([cv.IMWRITE_JPEG_SAMPLING_FACTOR,cv.IMWRITE_JPEG_SAMPLING_FACTOR_444])
    require(cv.imwrite(str(p),source,params),'poster')
    image=cv.imread(str(p),cv.IMREAD_COLOR)
    require(source.shape==image.shape,'poster shape')
    return dict(frame=POSTER,second=round(POSTER/60,6),width=seg.width,height=seg.height,
          raw_yuv420_sha256=frame_hash(raw),jpeg=digest(p),psnr=round(cv.PSNR(source,image),3))
def matrix():
    a=255./219.
    r,v=1.5748*255./224.,1.8556*255./224.
    u0,w0=-.187324*255./224.,-.468124*255./224.
    return np.asarray([[a,v,0,-a*16.-v*128.],[a,u0,w0,-a*16.-(u0+w0)*128.],
                       [a,0,r,-a*16.-r*128.]],dtype='f4')
TRANSFORM=matrix()
def proof_color(raw,w,h,left=0,top=0,width=None,height=None):
    # All cropped boxes have even origins. Use direct scaling of the native
    # luma and the separate chroma planes for inexpensive private boards.
    rows=raw.shape[0]*2//3
    cols=raw.shape[1]
    width=cols if width is None else width
    height=rows if height is None else height
    y=raw[top:top+height,left:left+width]
    u,v=raw[rows:].reshape(2,rows//2,cols//2)
    ys=slice(top//2,(top+height)//2)
    xs=slice(left//2,(left+width)//2)
    chroma=cv.INTER_AREA if width>2*w else cv.INTER_LINEAR
    y1=cv.resize(y,(w,h),interpolation=cv.INTER_AREA if width>=w else cv.INTER_LINEAR)
    aa=cv.resize(u[ys,xs],(w,h),interpolation=chroma)
    bb=cv.resize(v[ys,xs],(w,h),interpolation=chroma)
    return cv.transform(cv.merge((y1,aa,bb)),TRANSFORM)
def chunks(items,count):
    for i in range(0,len(items),count):yield items[i:i+count]
class Study:
    def __init__(self,seg):
        self.seg=seg
        self.todo=defaultdict(list)
        self.boards={}
        self.base=Path('proofs')/seg.tag
        self.base.mkdir(parents=True,exist_ok=True)
        a,b=seg.bounds[0],seg.bounds[-1]
        def add(name,frames,size=432,n=12,cols=3,detail=False):
            rows=[f for f in frames if a<=((f[0] if detail else f))<b]
            for i,group in enumerate(chunks(rows,n)):
                board=f'{name}-{i+1}.jpg'
                h=round(size*(.53 if detail else 9/16))
                heading=28
                canvas=np.full((((len(group)+cols-1)//cols)*(h+heading),size*cols,3),31,'u1')
                self.boards[board]=canvas
                for j,q in enumerate(group):
                    frame,px,py=q if detail else (q,None,None)
                    row,col=divmod(j,cols)
                    y,x=row*(h+heading),col*size
                    cv.putText(canvas,f'{frame}    {frame/60.:.3f}s',(x+10,y+20),cv.FONT_HERSHEY_SIMPLEX,
                               .49,(219,225,230),1,cv.LINE_AA)
                    self.todo[frame].append((board,x,y+heading,size,h,px,py))
        if seg.tag=='pressure':
            add('trigger',[1800,1821,1831,1842,1847,1854,1857,1862,1874,1883,1893,1906,
                           1925,1945,1946,1955,1964,1975,1984,1999,2012,2019,2030,2033])
            add('print',[2034,2035,2037,2040,2044,2048,2056,2067,2076,2081,2087,2091,
                         2096,2100,2104,2108,2114,2116,2117,2118,2125,2136,2162,2206],504)
            add('fold',[(f,960,664) for f in range(2113,2122)],460,9,3,True)
        else:
            guide=load('edit.json')
            samples=sorted(set(t['sample'] for t in guide)|{6,43,223,295,462,713,803,1223,1300,1319,1387,
                  1502,1565,1629,1801,1984,2034,2056,2094,2117,2136,2339,2476,2534,2569,2591,2592,2699})
            add('cut',samples,426)
            # Preserve the actual paint-to-type edge at the earliest reveal.
            # A second board follows each physical alignment of the same verb.
            add('ink',[0,4,8,11,20,37,42,45,49,53,60,67],375)
            add('verbs',[370,576,632,697,804,963,1279,1629,1846,1918,2014,2056,
                         2079,2098,2115,2117,2125,2136,2178,2282,2338,2340,2381,2418],411)
            add('details',load('details.json'),490,15,3,True)
            entries=sorted({f for t in guide if 'line' in t for f in (t['readable'],t['read_until']-1)})
            add('read',entries,387,12)
            if seg.tag=='master':
                add('pair',[1061,1062,1085,1086,1091,1097,1101,1109,1114,1117,1122,1127,
                            1130,1133,1136,1138,1141,1145,1147,1150,1154,1160,1167,1173,
                            1187,1190,1193,1195,1197,1200,1207,1213,1223,1224,1249,1281],
                    320,12,4)
                add('height',[(1097,1395,590),(1118,958,555),(1136,1297,714),
                    (1142,643,584),(1145,680,548),(1154,931,448),
                    (1173,1297,674),(1195,1180,664),(1207,1258,724),
                    (1213,1258,724),(1223,1258,724),(1224,1258,724)],528,12,3,True)
                add('spacing',[307,309,310,311,312,313,314,316,318,320,322,324,
                    674,677,681,685,688,691,694,697,919,922,924,928],427)
                add('roll',[1294,1298,1300,1304,1308,1310,1312,1313,1314,1315,1316,1317,
                            1318,1319,1320,1321,1323,1325,1326,1328,1330,1332,1334,1336],401)
                add('register',[(f,960,664) for f in range(2113,2122)],523,9,3,True)
                add('motion',[(f,x,y) for f,x,y in (
                   (43,892,540),(115,893,540),(180,900,570),(279,975,540),
                   (312,860,540),(690,910,541),(1316,1022,604),(1508,1543,520),
                   (1511,1550,520),(1515,1550,520),(2388,861,71),(2519,1484,601))],
                   473,12,3,True)
            if seg.tag=='preview':
                add('edges',sorted({f for t in guide if 'line' in t for f in (t['readable']-2,t['read_until']+1)}),366,12)
                add('handoff',[298,302,303,306,309,312,2151,2153,2154,2515,2517,2519],430)
                add('timing',[94,133,145,151,154,165,220,224,278,305,308,316,
                             478,492,499,596,639,672,678,702,717,768,793,859,
                             1022,1070,1086,1091,1111,1128,1142,1155,1224,1259,1279,1316,
                             1320,1375,1413,1447,1516,1579,1580,1661,1746,1757,1775,1839,
                             1876,1947,1967,1998,2016,2037,2061,2076,2108,2119,2267,2275,
                             2344,2385,2397,2414,2450,2497,2517,2525,2541,2555,2567,2581],372)
    def accept(self,raw,frame):
        if frame not in self.todo:return
        for board,x,y,w,h,px,py in self.todo.pop(frame):
            if px is None:small=proof_color(raw,w,h)
            else:
                scale=self.seg.width/1920.
                wc=round(540.*scale/2)*2
                hc=round(286.*scale/2)*2
                dx=max(0,min(self.seg.width-wc,round((px*scale-wc*.5)/2)*2))
                dy=max(0,min(self.seg.height-hc,round((py*scale-hc*.5)/2)*2))
                small=proof_color(raw,w,h,dx,dy,wc,hc)
            self.boards[board][y:y+h,x:x+w]=small
    def seal(self):
        require(not self.todo,('missing study',list(self.todo)))
        for key,b in self.boards.items():store_picture(self.base/key,b,97)
        return sorted(self.boards)
def bbox(y,cut=143):
    pts=cv.findNonZero(cv.compare(y,cut,cv.CMP_LT))
    if pts is None:raise ValueError('empty mark')
    x0,y0,w,h=cv.boundingRect(pts)
    return x0,y0,x0+w,y0+h
def lock_colors(raw,width,height):
    # The signature gives two large, known colors in the delivered file.
    # Measure their interiors after independently computing limited Rec.709
    # codes. Check the paper outside the centered artwork for residual ink.
    from ink import PAPER,DARK,rgb,brand
    from sign import LOCK
    a,b,c,d=brand()[1]
    expected_width=LOCK*width/1920.
    expected_height=expected_width*(d-b)/(c-a)
    y=raw[:height]
    u,v=raw[height:].reshape(2,height//2,width//2)
    def code(tone):
        red,green,blue=rgb(tone)
        luma=.2126*red+.7152*green+.0722*blue
        return np.array([16.+219./255.*luma,128.+224./255.*(blue-luma)/1.8556,
                         128.+224./255.*(red-luma)/1.5748])
    qx=round((width-expected_width)*.5)
    qy=round((height-expected_height)*.5)
    covered=cv.erode(cv.compare(y,83,cv.CMP_LT),np.ones((4,4),'u1'))!=0
    patch=covered[1::2,1::2]
    require(cv.countNonZero(covered.astype('u1'))>200,'unresolved mark')
    edge=(round(width*.028)//2)*2
    measured_paper=np.array([np.median(y[edge:edge*2,edge:edge*2]),
        np.median(u[edge//2:edge,edge//2:edge]),np.median(v[edge//2:edge,edge//2:edge])])
    measured_ink=np.array([np.median(y[covered]),np.median(u[patch]),np.median(v[patch])])
    checks={}
    for name,pixel,reference in (('paper',measured_paper,code(PAPER)),('ink',measured_ink,code(DARK))):
        diff=float(np.max(np.abs(pixel-reference)))
        require(diff<=4.2,('decoded color',name,pixel,reference))
        checks[name]=dict(median=pixel.tolist(),expected=np.round(reference,3).tolist(),worst=round(diff,4))
    slack=round(width*.019)
    outer=np.abs(y.astype('i2')-int(round(code(PAPER)[0])))
    outer[qy-slack:height-qy+slack,qx-slack:width-qx+slack]=0
    checks['stray_dark_pixels']=int(np.sum(outer>16))
    require(checks['stray_dark_pixels']==0,checks)
    l,t,r,bt=bbox(y)
    checks['size_error']=[round(r-l-expected_width,3),round(bt-t-expected_height,3)]
    require(max(map(abs,checks['size_error']))<=2.1,checks)
    return checks
def inspect_stream(seg,seeks=True):
    gated()
    t0=perf_counter()
    print(pulse(),seg.tag,'strict decode',flush=True)
    vui=trace_vui(seg.target)
    boards=Study(seg)
    if seg.tag=='master':
        import height_audit
        pair_geometry,pair_colors=[],[]
    argv=['ffmpeg.exe','-hide_banner','-nostdin','-nostats','-loglevel','error','-xerror',
            '-err_detect','explode','-threads','2','-i',str(seg.target),'-map','0:v:0','-an','-sn','-dn',
            '-fps_mode','passthrough','-pix_fmt','yuv420p','-threads','1','-f','rawvideo','pipe:1']
    width=seg.width
    height=seg.height
    data=np.empty((height*3//2,width),'u1')
    previous=np.empty((height,width),'u1')
    y=data[:height]
    d=np.empty_like(previous)
    hold=None
    chroma_hold=None
    chroma_metric=[]
    color_swatches=None
    stability=[]
    extrema=[]
    captures={}
    poster_record=None
    joins=set(seg.bounds[:-1])
    raw=bytes_of(data)
    path=seg.folder/'decode.log'
    with path.open('wb') as err:
        proc=subprocess.Popen(argv,stdin=subprocess.DEVNULL,stdout=subprocess.PIPE,stderr=err,
            creationflags=NO_WINDOW,bufsize=2**20)
        try:
            for i,f in enumerate(range(seg.bounds[0],seg.bounds[-1])):
                require(proc.stdout.readinto(raw)==raw.nbytes,('truncated',f))
                if f in joins:captures[f]=frame_hash(data)
                if i:
                    cv.absdiff(previous,y,dst=d)
                    mean=cv.mean(d)[0]
                    threshold=cv.countNonZero(cv.compare(d,3,cv.CMP_GT))
                    max_diff=int(cv.minMaxLoc(d)[1])
                    extrema.append((f,round(mean,7),threshold,max_diff))
                np.copyto(previous,y)
                if f==POSTER:
                    pick=Path('poster.jpg') if seg.tag=='master' else boards.base/'poster.jpg'
                    poster_record=poster(data,seg,pick)
                if f>=HELD:
                    if hold is None:
                        hold=y.copy()
                        chroma_hold=data[height:].copy()
                        color_swatches=lock_colors(data,width,height)
                    err_c=cv.absdiff(chroma_hold,data[height:])
                    chroma_metric.append((f,round(cv.mean(err_c)[0],7),int(cv.minMaxLoc(err_c)[1])))
                    cv.absdiff(hold,y,dst=d)
                    box=bbox(y)
                    stability.append((f,box,round(cv.mean(d)[0],7),int(cv.minMaxLoc(d)[1])))
                if seg.tag=='master':
                    if 1109<=f<=1207:pair_geometry.append(height_audit.read_clearance(y,f))
                    if f in (1213,1223,1224,1249):pair_colors.append(height_audit.read_value(data,f,proof_color))
                boards.accept(data,f)
                if i%126==0:pulse()
            require(not proc.stdout.read(1),'extra video data')
            require(proc.wait(timeout=45)==0,'decoder error')
        except BaseException:
            if proc.poll() is None:proc.kill()
            proc.wait()
            detail=path.read_text(errors='replace')[-1600:]
            if detail:print(detail,flush=True)
            raise
    require(not path.stat().st_size,('decode stderr',path))
    require(poster_record is not None,'missing poster')
    locked={}
    if seg.length==LENGTH:
        starts=[r[1] for r in stability]
        a,b,c,d=starts[0]
        off=((a+c-width)*.5,(b+d-height)*.5)
        max_xy=max(max(abs(z-w) for z,w in zip(q,starts[0])) for q in starts)
        locked=dict(first=stability[0][0],count=len(stability),visible=[a,b,c,d],
              center_error=off,max_edge_drift=max_xy,max_mean_diff=max(r[2] for r in stability),
              max_single_pixel_diff=max(r[3] for r in stability),
              max_chroma_mean=max(z[1] for z in chroma_metric),
              max_chroma_sample=max(z[2] for z in chroma_metric),colors=color_swatches)
        require(max_xy<=1 and max(map(abs,off))<=1.,locked)
        require(locked['max_mean_diff']<.15 and locked['max_chroma_mean']<.15,locked)
        require(locked['count']==LENGTH-HELD,locked)
    files=boards.seal()
    result=check_seeks(seg,captures) if seeks else []
    report=dict(file=digest(seg.target),vui=vui,strict_decode=True,decoded_frames=len(extrema)+1,
            joins=result,hold=locked,poster=poster_record,boards=files,seconds=round(perf_counter()-t0,3))
    if seg.tag=='master':report['height']=height_audit.result(pair_geometry,pair_colors,seg.folder)
    save(seg.folder/'decoded.json',report)
    save(seg.folder/'cadence.json',dict(metrics=['frame','abs_mean_y','over_3','abs_max_y'],
        deltas=extrema,locked=stability,chroma=chroma_metric))
    print(pulse(),report['decoded_frames'],'frames','hold',locked,'decoded seconds',report['seconds'],flush=True)
    return report
if __name__=="__main__":
    gated()
    if len(sys.argv)!=2:raise ValueError('Specify the existing pressure, preview or master file')
    inspect_stream(RECIPES[sys.argv[1]])
