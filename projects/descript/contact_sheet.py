"""Review the actual compressed cut at the transients that carry the story.

The 480px decode already used for reading supplies small contact prints.
The same strict AVC decode also selects the 15 native joints for optical
inspection, with no second pass and no folder full of extracted pictures.
"""
from press import *

GATES={
    'start':[
        (0,10,37,62,69,117),
        (144,179,191,217,248,281),
        (289,301,309,317,326,382),
        (414,418,438,493,505,519),
        (661,673,694,719,720,743),
        (778,808,828,846,860,892)],
    'exchange':[
        (918,926,936,944,946,947),
        (948,949,951,952,954,955),
        (957,960,963,964,966,968),
        (969,970,971,972,973,974),
        (975,976,977,978,979,980),
        (981,982,983,986,989,991)],
    'transfer':[
        (964,984,1038,1051,1062,1077),
        (1102,1116,1124,1145,1156,1184),
        (1228,1246,1252,1257,1265,1275),
        (1280,1287,1294,1305,1322,1365),
        (1386,1397,1405,1413,1424,1439),
        (1445,1451,1459,1465,1474,1495)],
    'caption':[
        (1532,1554,1567,1578,1582,1591),
        (1607,1620,1632,1644,1654,1674),
        (1676,1680,1685,1689,1694,1697),
        (1705,1721,1736,1752,1764,1778),
        (1798,1820,1833,1847,1862,1878),
        (1898,1913,1933,1947,1968,1974)],
    'compare':[
        (1978,1982,1987,1993,1997,2003),
        (2009,2013,2016,2022,2028,2034),
        (2038,2042,2046,2051,2056,2060),
        (2079,2093,2111,2117,2120,2124),
        (2129,2143,2159,2174,2195,2211),
        (2223,2232,2244,2261,2292,2312)],
    'last':[
        (2371,2381,2384,2388,2391,2397),
        (2405,2473,2483,2492,2503,2520),
        (2526,2532,2537,2541,2550,2555),
        (2556,2562,2570,2575,2580,2584)],
}
TEST={
    'transfer':[
        (1141,1156,1184,1202,1218,1234),
        *GATES['transfer'][2:],
        (1500,1512,1522,1532,1544,1558)]
}
def native_filter(job):
    """Return one additional filter branch to the verifier, when applicable."""
    if job.name!='native':
        return '[0:v]split=2[unit][small]','',[]
    picks=json.loads((ROOT/'details.json').read_text(encoding='utf-8'))
    assert len(picks)==15 and picks==sorted(picks)
    w,h=512,186
    def pos(k,start,total):
        bits=[]
        for i,pick in enumerate(picks):
            coordinate=max(0,min(total-start,pick[k]-start//2))
            bits.append(f'{2*(coordinate//2)}*eq(n,{i})')
        return '+'.join(bits)
    frames='+'.join(f'eq(n,{f})' for f,x,y in picks)
    X,Y=pos(1,w,W),pos(2,h,H)
    options=(f";[joints]select='{frames}',crop={w}:{h}:'{X}':'{Y}',"
            'scale=iw:ih:in_color_matrix=bt709:in_range=limited:out_range=full:flags=spline+accurate_rnd+full_chroma_int,'
            'format=rgb24,tile=layout=3x5:margin=8:padding=8:color=0x27181e[close]')
    target=str(PROOF/'native-joints.png')
    suffix=['-map','[close]','-fps_mode','passthrough','-c:v','png','-threads:v','1',
            '-compression_level','3','-f','image2','-update','1',target]
    options+=(";[letter]select='eq(n,1457)+eq(n,1458)+eq(n,1459)',"
        'crop=440:194:398:56,scale=iw:ih:in_color_matrix=bt709:in_range=limited:out_range=full:flags=spline+accurate_rnd+full_chroma_int,'
        'format=rgb24,tile=layout=3x1:margin=8:padding=8:color=0x27181e[touch]')
    suffix+=['-map','[touch]','-fps_mode','passthrough','-c:v','png','-threads:v','1',
            '-compression_level','3','-f','image2','-update','1',str(PROOF/'native-touch.png')]
    return '[0:v]split=4[unit][small][joints][letter]',options,suffix

def verify_crop():
    img=cv2.imread(str(PROOF/'native-joints.png'))
    assert img.shape==(5*186+6*8,3*512+4*8,3),img.shape
    levels=[float(np.ptp(img[8+y*194:8+y*194+186,8+x*520:8+x*520+512]))
            for y in range(5) for x in range(3)]
    assert len(levels)==15 and min(levels)>10,levels
    triple=cv2.imread(str(PROOF/'native-touch.png'))
    assert triple.shape==(210,1352,3),triple.shape
    joins=[]
    # At x=519 the T ends on y=185. The leading cell is approaching
    # vertically. Test the narrow band immediately below that letter.
    for i in range(3):
        x=8+i*448+519-398
        y=8+190-56
        samples=triple[y:y+13,x-1:x+2,:]
        joins.append(round(float(np.mean(np.max(samples,axis=2)<135)),3))
    assert joins[0]<.10 and min(joins[1:])>.90,joins
    return dict(file='native-joints.png',contrast_ranges=levels,
            contact_file='native-touch.png',dark_fractions_at_1457_1458_1459=joins)

class Frames:
    def __init__(self,job):
        self.job=job
        self.groups=TEST if job.name=='test' else GATES
        self.desired={f for group in self.groups.values() for line in group for f in line}
        self.pics={}
    def take(self,f,pic):
        if f in self.desired:
            self.pics[f]=cv2.resize(pic,(288,162),interpolation=cv2.INTER_AREA)
    def finish(self,deltas):
        assert self.desired==set(self.pics)
        names=[]
        for tag,group in self.groups.items():
            w,h=288,162
            board,c=layer((w+7)*6+7,(h+37)*len(group)+7,INK)
            for i,line in enumerate(group):
                for j,f in enumerate(line):
                    x,y=7+j*(w+7),7+i*(h+37)
                    c.drawImage(dataimg(cv2.cvtColor(self.pics[f],cv2.COLOR_BGR2BGRA)),x,y)
                    value=deltas[f-self.job.a-1] if f>self.job.a else 0
                    label(c,f'{f:04d}    {f/FPS:.2f} s',x+2,y+h+15,16,CREAM)
                    # Area-mean absolute difference is a meter for the scale
                    # of the preceding change. A hard cut should score high.
                    high=max(1.,78*min(1.,math.log1p(value)/math.log(150.)))
                    seg(c,x+193,y+h+14,x+271,y+h+14,PLUM,3)
                    seg(c,x+193,y+h+14,x+193+high,y+h+14,MELON,3)
            name=self.job.name+'-motion-'+tag+'.jpg'
            jpg(PROOF/name,board.makeImageSnapshot(),98)
            names.append(name)
        self.pics.clear()
        return dict(names=names,seen=len(self.desired))
