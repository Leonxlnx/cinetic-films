"""Native crops chosen from high-motion regions and principal control contacts."""
from device import *
from masterplan import save
from collections import defaultdict

# Coordinates are top left in a 1920 by 1080 camera. Each 408 by 243 sample
# is copied 1:1, including the fast right edge where the last iris opens.
QUALITY={
    'motion':[(35,428,135),(65,1508,703),(737,516,583),(889,260,343)],
    'type':[(924,761,192),(925,761,192),(1006,1320,354),(1174,788,0)],
    'result':[(1351,0,290),(1398,1512,371),(1548,997,466),(1549,997,393)],
    'paper':[(1584,884,455),(1600,716,323),(1617,1340,431),(1618,1324,63)],
    'reverse':[(2264,672,273),(2356,1512,384),(2358,1512,384),(2477,770,405)]
}
WINDOWS={k:(x,y) for group,entries in QUALITY.items() for k,x,y in entries}

def gray(a):
    return cv.transform(a.astype('f4'),np.array([[.2126,.7152,.0722]],'f4'))

def check(a,b):
    # Median and tail luma errors in the native contact window. At fine
    # colored edges 4:2:0 encoding also causes larger per-channel deviations.
    d=cv.absdiff(a,b)
    l=cv.absdiff(gray(a),gray(b))
    m=np.quantile(l,[.5,.95,.99,.999])
    return dict(rgb_mean=round(float(d.mean()),4),rgb_peak=int(d.max()),
                luma_mean=round(float(l.mean()),4),luma_peak=round(float(l.max()),3),
                luma_quantiles=m.round(4).tolist(),fraction_gt8=round(float((l>8.).mean()),7))

class Fine:
    def __init__(self):
        self.items={}
        self.report={}
        self.plate={}
    def feed(self,k,original,encoded):
        if k==2047:
            from print_match import reference,errors
            plate=reference(ROOT/'extras'/'after.svg')
            self.plate=dict(frame=k,raw=errors(plate,original),movie=errors(plate,encoded))
        if k not in WINDOWS:return
        x,y=WINDOWS[k]
        a=original[y:y+243,x:x+408]
        b=encoded[y:y+243,x:x+408]
        assert a.shape==b.shape==(243,408,3)
        delta=cv.convertScaleAbs(cv.absdiff(a,b),alpha=6.)
        self.items[k]=[Image.fromarray(t.copy()) for t in (a,b,delta)]
        self.report[k]=dict(x=x,y=y,**check(a,b))
    def write(self,destination):
        folder=destination/'native'
        folder.mkdir(exist_ok=True,parents=True)
        for group,frames in QUALITY.items():
            sheet=Image.new('RGB',(3*414,len(frames)*264),(11,16,24))
            pen=ImageDraw.Draw(sheet)
            for i,(k,x,y) in enumerate(frames):
                for j,name in enumerate(('Native camera','Decoded H.264','RGB difference, 6x')):
                    top=i*264;left=j*414
                    sheet.paste(self.items[k][j],(left,top))
                    pen.text((left+3,top+245),f'{k}     {x}, {y}     {name}',(165,193,215))
            sheet.save(folder/(group+'.png'),compress_level=2)
        assert set(self.items)==set(WINDOWS)
        max_label=max(self.report,key=lambda t:self.report[t]['luma_mean'])
        print('Native samples',len(self.report),'highest local mean luma difference',max_label,self.report[max_label],flush=True)
        print('Printed SVG against actual frame',self.plate,flush=True)
        save(folder/'edges.json',dict(width=408,height=243,worst_mean=max_label,
            units='Decoded Rec.709 RGB code differences. Luma quantiles are 50, 95, 99 and 99.9 percent.',
            samples=self.report,printed_svg=self.plate))
        return self.report
