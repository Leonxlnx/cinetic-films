"""Inspect the actual 390 px picture and the native crops around critical contacts."""
from device import *
from fit import gather
from collections import defaultdict

def labels():
    table=defaultdict(list)
    def add(times,*words):
        for k in times:table[k].extend(words)
    add([183,199,211],'Change','one','thing.')
    add([286,351,375,391],'Top 6')
    add([286,351,375,391,401,426],'Line 7')
    add([401],'Top 1')
    add([426,780],'Top 12')
    add([611,634,672],'And the','other','half?')
    add([859,893,900,923,931,983],'Copilot Next Edit Suggestion','Go To / Accept')
    add([859,893,908,918],'Tab')
    add([983,1006,1011,1518,1548,1558],'Tab legend')
    add([1318,1325,1398,1455,1517,1548],'Proposed 12','Bottom 6')
    add([1318,1325,1351,1368,1398,1440,1450,1517,1548,1549,1562,1571],'Line 23')
    add([1549,1562,1571],'Bottom 12')
    add([2364,2388,2477,2607,2615],'GitHub Copilot','Next edit suggestions')
    return table
LETTERING=labels()
PANELS={
    'focus':[286,351,375,391,401,426,780,859,893,900,907,915,920,924,929,934,942,955],
    'first':[963,983,1002,1006,1007,1011,1015,1021,1024,1027,1030,1041],
    'jump':[1086,1107,1161,1213,1227,1246,1277,1296,1318,1325,1368,1398],
    'review':[1318,1325,1351,1368,1398,1440,1450,1486,1517,1548,1549,1562],
    'second':[1455,1490,1503,1517,1525,1544,1548,1549,1551,1557,1562,1566,1571,1572,1573],
    'roll':[1580,1583,1586,1589,1592,1595,1598,1599,1600,1601,1602,1603,1604,1605,1606,1607,1608,1610],
    'tips':[1779,1815,1849,1863,1875,1880,1888,1898,1903,1913,1935,1945,1963,1974,2047],
    'back':[2047,2081,2095,2107,2115,2127,2134,2141,2156,2164,2175,2186],
    'return':[2186,2216,2247,2280,2312,2320,2332,2345,2353,2355,2358,2364,2388,2418,2451,2477,2555,2615],
}
RAILS={
    'menu':((736,192,509,223),[898,901,905,914,922,924,925,926,928,930,934,941]),
    'seam':((1529,392,391,238),[2348,2351,2353,2354,2355,2356,2357,2358,2359,2360,2361,2362]),
    'cream':((0,634,263,178),[2476,2477,2478,2479,2480,2481]),
    'tail':((632,234,292,279),[2610,2611,2612,2613,2614,2615]),
    'wall':((0,300,373,317),[2520,2521,2522,2541,2542,2543]),
    'fold':((678,322,478,361),[1599,1600,1601,1602,1603,1604,1605,1606]),
}
RANGE_FAN=tuple(range(1834,1945))+tuple(range(2047,2187))
RANGE_CLOSE=range(2353,2616)
KEYS=set(LETTERING)|set(sum(PANELS.values(),[]))|set(sum([v[1] for v in RAILS.values()],[]))

def contrast(pic,bounds):
    # This is local display contrast after decoding and box filtering.
    # Percentiles reject one isolated edge or bright compression excursion.
    h,w,_=pic.shape
    x0,y0,x1,y1=np.rint(np.array(bounds)*np.array([w/1920.,h/1080.,w/1920.,h/1080.])).astype(int)
    tile=pic[max(y0-1,0):min(y1+1,h),max(x0-1,0):min(x1+1,w)]
    rgb=tile.astype('f4')/255.
    light=np.where(rgb<=.04045,rgb/12.92,((rgb+.055)/1.055)**2.4)
    luma=light@np.array([.2126,.7152,.0722],'f4')
    low,high=np.quantile(luma,[.12,.93])
    return dict(local_ratio=round(float((high+.05)/(low+.05)),3),
                ink_bounds=[int(v) for v in (x0,y0,x1,y1)],height=int(y1-y0))

def clearance(records):
    """Signed clearances of the projected labels during each live interaction."""
    zones=[('Go To / Accept','Pointer',909,1006),('Pointer','Cap',923,1006),
           ('Go To / Accept','Cap',923,1006),('Proposed 12','Cap',1486,1548),
           ('Bottom line','Cap',1486,1571)]
    measurements=[]
    for left,right,start,stop in zones:
        gaps=[]
        for k in range(start,stop+1):
            step=records[k]
            if left not in step or right not in step:continue
            a,b=step[left],step[right]
            if min(a['alpha'],b['alpha'])<=.25:continue
            gaps.append((float(b['box'][0]-a['box'][2]),k))
        value,k=min(gaps)
        measurements.append(dict(left=left,right=right,first=gaps[0][1],last=gaps[-1][1],
            tested=len(gaps),closest=k,pixels={str(w):round(value*w/1920.,3) for w in (320,390,1920)}))
    return measurements

def margins(pic):
    # The paper moves against #080C10. Report low and high outline thresholds
    # instead of trusting a single arbitrary cutoff at the moving tips.
    rows=[]
    for threshold in (41,84):
        mask=(pic[:,:,1]>threshold)|(pic[:,:,2]>threshold)
        y,x=np.nonzero(mask.sum(1)>=4)[0],np.nonzero(mask.sum(0)>=4)[0]
        if len(y):rows.append([int(x[0]),int(y[0]),int(pic.shape[1]-1-x[-1]),int(pic.shape[0]-1-y[-1])])
    return rows

def contours(pic):
    # The number is deliberately two pieces before the self-occlusion.
    result={}
    for level in (38,81,151):
        mask=np.any(pic>level,axis=2).astype('u1')
        n,_,rectangles,_=cv.connectedComponentsWithStats(mask,connectivity=8)
        parts=sorted((r for r in rectangles[1:] if r[4]>80),key=lambda q:-q[4])
        result[str(level)]=np.array(parts[:6],dtype='i4').tolist()
    return result

def crease(pic,words=None):
    # Exclude the lettering and inspect the extreme margins between the two
    # printed fields. At full closure these regions must be covered by paper.
    a=pic[452:632,:80,:]
    b=pic[452:632,-80:,:]
    line=np.hstack((a,b))
    dim=line.mean(2)
    row=dict(minimum=round(float(dim.min()),2),dark_pixels=int((dim<90.).sum()),
             dark_columns=int((dim<90.).any(0).sum()))
    if words and 'GitHub Copilot' in words:
        # Inspect the unprinted cream around the text including strips
        # crossing the join. Keep shadows. Compare against a local median
        # to isolate a thin dark line from the slow settling light.
        luma=cv.cvtColor(pic[316:756],cv.COLOR_RGB2GRAY)
        neighbors=cv.medianBlur(luma,5)
        thin=cv.subtract(neighbors,luma)
        for label in ('GitHub Copilot','Next edit suggestions'):
            x,y,r,b=words[label]['box']
            thin[max(0,floor(y)-336):ceil(b)-296, floor(x)-20:ceil(r)+20]=0
        _,high,_,xy=cv.minMaxLoc(thin)
        row['panel']=dict(peak=round(float(high),2),at=[xy[0],xy[1]+316],
                          above12=cv.countNonZero(cv.compare(thin,12,cv.CMP_GT)),
                          above40=cv.countNonZero(cv.compare(thin,40,cv.CMP_GT)))
        # The iris tips sweep down from the top. The green tips move up
        # from below. At small-player size trace the inner contour where
        # the ink returns to cream. Measure the profile, preserving holes.
        small=cv.resize(pic,(390,219),interpolation=cv.INTER_AREA).astype('i2')
        for name,band,start in [('upper',small[:80,:,2]-small[:80,:,0],0),
                                ('lower',small[139:,:,1]-small[139:,:,0],139)]:
            mask=band>19
            valid=mask.any(axis=0)
            yy=np.arange(80)[:,None]+start
            height=np.max(np.where(mask,yy,0),0) if not start else np.min(np.where(mask,yy,219),0)
            candidates=height[valid]
            row[name]=dict(columns=int(valid.sum()),
                mean=round(float(candidates.mean()),3) if len(candidates) else None,
                profile=[int(height[q]) if valid[q] else None for q in range(10,390,20)])
    return row

class Gate:
    def __init__(self,width=390,heavy=True):
        self.width=width
        self.height=round(width*9/16)
        self.records=gather().by_time
        self.labels=[]
        self.thumb={}
        self.crops=defaultdict(dict)
        self.tips={}
        self.edges={}
        self.seams={}
        self.full=heavy
        self.frames=set(KEYS)
        if heavy:self.frames.update(RANGE_FAN,RANGE_CLOSE)
    def feed(self,k,pic):
        if k not in self.frames:return
        if k in KEYS:
            tile=cv.resize(pic,(self.width,self.height),interpolation=cv.INTER_AREA)
            self.thumb[k]=Image.fromarray(tile)
            for label in LETTERING.get(k,[]):
                info=self.records[k][label]
                self.labels.append(dict(label=label,frame=k,**contrast(tile,info['box'])))
            for key,((x,y,w,h),frames) in RAILS.items():
                if k in frames:self.crops[key][k]=Image.fromarray(pic[y:y+h,x:x+w])
        if k in RANGE_FAN:self.tips[k]=margins(pic)
        if 1598<=k<=1607:self.edges[k]=contours(pic)
        if 2353<=k<=2615:self.seams[k]=crease(pic,self.records.get(k))

    def save(self,path):
        path.mkdir(exist_ok=True,parents=True)
        for key,pan in PANELS.items():
            present=[k for k in pan if k in self.thumb]
            if present:board(self.thumb,present,path/(key+'.png'))
        for key,crops in self.crops.items():
            board(crops,sorted(crops),path/(key+'-native.png'),2)
        complete=[k for k,v in self.seams.items() if k>=2358 and v['dark_pixels']>0]
        tight=np.array(list(self.tips.values())).min(axis=0).tolist() if self.tips else None
        values=defaultdict(list)
        for item in self.labels:values[item['label']].append(item)
        minima={key:min(rows,key=lambda x:x['local_ratio']) for key,rows in values.items()}
        record=dict(width=self.width,height=self.height,
            definition='Local relative-luminance ratio, bright percentile 93 to dark percentile 12, after area filtering.',
            labels=self.labels,lowest=minima,tip_margins=self.tips,closest_ltrb=tight,
            order=['left','top','right','bottom'],thresholds=[41,84],turn=self.edges,
            action_clearance=clearance(self.records),
            clearance_note='Projected bounding rectangles during the action, when both opacities exceed 0.25. Positive values indicate a gap.',
            seam_note='Outer margins and unprinted central cream on the decoded page. Panel values compare each pixel to a 5 by 5 median. Upper and lower profiles measure where the iris and green return to cream at a 390 px player width.',
            outer_seam=self.seams,checks_after_2358=complete)
        (path/'measurements.json').write_text(json.dumps(record,indent=2),'utf8')
        print('Closest print approach',tight,'seam checks',complete,'type',len(self.labels),flush=True)
        return record

def board(source,frames,path,columns=3):
    w,h=source[frames[0]].size
    board=Image.new('RGB',(columns*(w+5),ceil(len(frames)/columns)*(h+18)),(12,17,25))
    pen=ImageDraw.Draw(board)
    for i,k in enumerate(frames):
        x=i%columns*(w+5);y=i//columns*(h+18)
        board.paste(source[k],(x,y))
        pen.text((x+3,y+h+1),str(k),(173,194,225))
    board.save(path,compress_level=2)
