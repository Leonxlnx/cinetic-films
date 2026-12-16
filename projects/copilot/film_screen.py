"""Small proof sheets. The final review uses the actual H.264 frames."""
from device import *
PANELS={
    'lead':[0,2,7,12,18,24,29,33,38,47,51,60,67,73,78,83,92,101,110,121,134],
    'first':[138,144,148,153,158,162,165,169,174,180,185,194,204,211,219,224,229,234],
    'hinge':[230,234,238,240,242,243,244,246,248,251,254,257,260,265,269,272,274,279,294,310,328],
    'edit':[279,312,328,339,346,351,356,363,368,374,375,381,394,397,403,407,408,413,432,438,444],
    'slit':[441,447,450,453,457,461,465,470,478,484,490,495,500,504,508,513,518,524,534,541,553],
    'question':[558,573,581,588,595,602,606,614,626,650,668,678,688,697,706],
    'arrow':[687,695,702,708,713,717,721,725,729,734,738,741,744,747,751,753,756,759,761,768,777],
    'menu':[783,807,821,831,835,838,842,856,871,891,906,916,925,931,936,945,957,972,992,1005,1006],
    'travel':[1006,1007,1010,1013,1016,1019,1022,1027,1033,1038,1045,1050,1057,1065,1071,1082,1092,1100,1108,1116,1124],
    'folio':[1133,1145,1153,1164,1171,1178,1185,1194,1201,1209,1215,1221,1226,1235,1244,1254,1266,1276,1286,1296,1306],
    'next':[1271,1288,1298,1303,1310,1317,1318,1329,1342,1365,1386,1400,1419,1437,1450,1462,1473,1482,1497,1506,1518],
    'accept':[1511,1522,1537,1542,1545,1547,1548,1549,1551,1554,1558,1564,1568,1572,1576,1579,1583,1586,1589,1591,1595],
    'number':[1548+k for k in (45,48,50,52,54,55,56,57,58,59,61,63,65,68,71,74,78,82,86,88,89)],
    'count':[1548+k for k in (87,89,92,95,98,101,104,107,111,118,123,128,134,141,148,151,154,158,164,179,197)],
    'open':[1764,1791,1822,1847,1856,1865,1870,1879,1886,1891,1898,1905,1911,1918,1926,1935,1948,1960,1974,1997,2047],
    'front':[1974,2014,2047,2071,2095,2115,2128,2141,2151,2160,2171,2186],
    'reverse':[2185,2186,2192,2206,2216,2222,2229,2240,2248,2255,2264,2272,2279,2288,2297,2306,2316,2325,2332,2345,2355],
    'end':[2350,2365,2381,2397,2414,2429,2444,2460,2477,2491,2509,2537,2566,2592,2615],
    'phone':[0,113,193,288,374,389,401,426,541,634,784,861,921,982,1107,1227,1329,1392,1537,1557,1592,1766,2048,2510],
}
class Study:
    def __init__(self):
        self.keys=set(k for frames in PANELS.values() for k in frames)
        self.pictures={}
        self.last=None
        self.lines=[]
    def add(self,k,pic):
        if k in self.keys:
            self.pictures[k]=Image.fromarray(cv.resize(pic,(390,219),interpolation=cv.INTER_AREA))
        y=cv.cvtColor(pic[::4,::4],cv.COLOR_RGB2GRAY)
        if self.last is not None:
            err=cv.absdiff(y,self.last)
            self.lines.append((k,round(float(err.mean()),4),round(float(y.mean()),3),int(np.max(err)),int(np.count_nonzero(err>14))))
        self.last=y
    def save(self,tag):
        folder=ROOT/'research'/tag
        folder.mkdir(parents=True,exist_ok=True)
        for key,frames in PANELS.items():
            w,h,n=(390,219,3) if key=='phone' else (336,189,3)
            board=Image.new('RGB',(n*(w+5),ceil(len(frames)/n)*(h+21)),(9,12,16))
            pen=ImageDraw.Draw(board)
            for i,k in enumerate(frames):
                x=i%n*(w+5);y=i//n*(h+21)
                im=self.pictures.get(k)
                if im is None:continue
                board.paste(im.resize((w,h),Image.Resampling.LANCZOS),(x,y))
                pen.text((x+4,y+h+1),f'{k}    {k/60.:.3f}s',(179,199,225))
            board.save(folder/(key+'.jpg'),quality=96,subsampling=0)
        data=dict(columns=['frame','mae','mean','max','count over 14'],values=self.lines)
        (folder/'movement.json').write_text(json.dumps(data),'utf8')
        print('Largest transitions',sorted(self.lines,key=lambda q:q[1],reverse=True)[:5],flush=True)

if __name__=='__main__':
    import subprocess as sp
    src=sys.argv[1]
    command=['ffmpeg','-nostdin','-v','error','-threads','2','-filter_threads','1','-i',str(ROOT/(src+'.mp4')),
             '-map','0:v:0','-an','-vf','scale=768:432:flags=lanczos:in_color_matrix=bt709:in_range=tv:out_range=pc',
             '-pix_fmt','rgb24','-threads','1','-f','rawvideo','-']
    pipe=sp.Popen(command,stdout=sp.PIPE)
    contact=Study();k=0
    while True:
        budget(ROOT)
        data=pipe.stdout.read(768*432*3)
        if not data:break
        contact.add(k,np.frombuffer(data,'u1').reshape(432,768,3))
        k+=1
    if pipe.wait()!=0 or k!=2616:raise ValueError((src,k))
    contact.save('encoded-'+src)
