"""Small monitoring sheets from the native render, before video compression.

A row contains the whole shot and a strip at 1:1, sampled on either side of
one action. No second paint or decode is needed during a chapter.
"""
from common import *
LANDMARKS=(
 (42,491,507),(84,638,640),(110,542,436),(225,505,360),(234,497,523),(254,297,512),(267,848,598),(284,843,339),
 (308,1130,399),(338,686,638),(389,1286,586),(422,1353,528),(441,1360,533),(482,730,968),(519,966,511),
 (555,959,175),(591,1627,674),(619,960,900),(632,929,810),(675,1169,700),(706,384,660),
 (738,468,641),(747,934,514),(759,1187,269),(766,1370,530),(783,571,796),(813,879,664),(872,752,685),(884,686,122),
 (914,1336,282),(928,1351,908),(956,1551,552),(991,929,539),(1041,1347,537),(1086,391,683),(1125,423,457),(1153,1663,139),
 (1234,966,535),(1257,1282,996),(1294,1092,467),(1350,903,441),(1434,1143,913),(1439,888,760),(1465,883,763),(1575,960,534),
 (1634,540,545),(1691,697,623),(1750,879,358),(1787,956,486),(1834,1021,955),(1850,1218,655),
 (1866,1028,526),(1883,924,572),(1892,987,586),(1904,869,599),
 (1916,1330,832),(1968,968,249),(2025,805,177),(2049,675,119),
 (2070,1440,589),(2085,969,138),(2110,1587,181),(2128,973,831),(2159,644,651),(2194,668,909),(2221,671,530),
 (2254,378,518),(2279,1300,875),(2304,743,644),(2351,853,171),(2398,742,650),(2475,960,897),(2533,880,654),
 (2568,957,470),(2591,962,656),(2695,952,460)
)
class Monitor:
    def __init__(self,index,begin,stop):
        self.frames={}
        self.out=H/'review'/'progress'/f'{index:02}.jpg'
        self.rows=[v for v in LANDMARKS if begin+2<=v[0]<stop-2]
        self.buf=np.full((len(self.rows)*226,1656,3),34,'uint8')
        for row,(f,x,y) in enumerate(self.rows):
            left=clamp(x-128,0,1920-256)
            top=clamp(y-99,0,1080-198)
            for i,n in enumerate(range(f-2,f+3)):
                self.frames.setdefault(n,[]).append((row,i,left,top))
    def __call__(self,f,bgra):
        for row,i,left,top in self.frames.get(f,()):
            x=360+i*259
            y=row*226+4
            if i==2:
                whole=cv.resize(bgra,(352,198),interpolation=cv.INTER_AREA)
                self.buf[y:y+198,4:356]=whole[:,:,:3]
            self.buf[y:y+198,x:x+256]=bgra[top:top+198,left:left+256,:3]
            color=(149,242,179) if i==2 else (168,168,168)
            cv.putText(self.buf,str(f),(x+3,y+15+198),cv.FONT_HERSHEY_SIMPLEX,.45,color,1,cv.LINE_AA)
    def finish(self):
        if not self.rows:return
        self.out.parent.mkdir(exist_ok=True,parents=True)
        from verify_master import jpg
        jpg(self.out,self.buf,97)
