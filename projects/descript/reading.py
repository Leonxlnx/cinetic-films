"""Mute-reading and edit checks on the pixels returned by the decoder.

Compare actual mobile-size lettering to the settled glyphs, including at the
two limits of each claimed reading interval. This is a diagnostic to guide
direct visual inspection, not an OCR claim. The spotlight and subtitle checks
are separate, derived from colors and spatial peaks in the decoded picture.
"""
from words import *
import cut,plan,script_ui as ui,cards,audition,splice
from scipy.signal import find_peaks
from scipy.ndimage import gaussian_filter1d
from collections import Counter

TW=480
TH=TW*9//16
Z=TW/W
ROWS=[r for r in plan.EDIT if 'line' in r or 'output' in r]
# Printed positions of the settled advertising copy in intended reading order.
# Position changes during a sustained reading interval are modeled separately.
SETTINGS=[
    (163,451,CY),(163,451,CY),(148,444,CY),(128,460,CY),
    (110,460,112),(110,460,112),(122,460,CY),(119,445,CY),(119,445,CY),
    (111,460,158),(111,460,158),(111,460,158),
    (146,460,CY),(124,460,946),(119,460,946),
    (138,460,133),(138,460,133),(182,490,490),
    (134,460,CY),(134,460,CY),(174,446,CY)]
assert len(ROWS)==len(SETTINGS)
def windows():
    for i,r in enumerate(ROWS):
        a,b=r['readable'],r['read_until']
        for j,t in enumerate((a,(a+b)//2,b-1)):yield t,i,j

def zone(i,f):
    size,wt,y=SETTINGS[i]
    if i==4:
        s=ease(f,400,431)
        size=mix(128,110,s)
        y=mix(CY,112,s)
    elif i==6:
        s=ease(f,744,790)
        size=mix(110,122,s)
        y=mix(112,CY,s)
    elif i==10:
        s=gate(f,1234,1264,1291,1323)
        size*=1-.08*s
        y-=28*s
    elif i in (12,13):
        y=mix(CY,946,cubic(f,1554,1605))
        if i==12:y-=ease(f,1565,1589)*173
    return size,wt,y

def label_text(i):
    return ROWS[i].get('line') or ROWS[i]['output']
def luma_edge(x):
    g=cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) if x.ndim==3 else x
    g=cv2.GaussianBlur(g,(3,3),.75)
    return cv2.magnitude(cv2.Sobel(g,cv2.CV_32F,1,0),cv2.Sobel(g,cv2.CV_32F,0,1))
@lru_cache(maxsize=64)
def reference(text,size,wt,track):
    v=run(text,size,wt,track)
    w,h=inkdim(v)
    wi,hi=ceil(w*Z)+4,ceil(h*Z)+4
    s,c=layer(wi,hi)
    with posed(c,wi*.5,hi*.5,Z):
        draw(c,v.path,WHITE)
    return luma_edge(pixels(s.makeImageSnapshot())[:,:,3])
def compare_ink(index,f,band):
    size,wt,y=zone(index,f)
    # The first word and adjacent camera window are separate elements.
    fields=('Edit','video') if index==0 else (label_text(index),)
    out=[]
    for field in fields:
        model=reference(field,size,wt,-.022 if index==17 else -.018)
        observed=luma_edge(band)
        assert observed.shape[0]>=model.shape[0] and observed.shape[1]>=model.shape[1]
        # Integral energies in double precision exclude flat paper. Some
        # SIMD paths can otherwise return ratios greater than unity when
        # the denominator rounds to zero on a very clean title frame.
        mh,mw=model.shape
        dot=cv2.matchTemplate(observed,model,cv2.TM_CCORR)
        energy=cv2.integral(observed*observed,sdepth=cv2.CV_64F)
        local=energy[mh:,mw:]-energy[:-mh,mw:]-energy[mh:,:-mw]+energy[:-mh,:-mw]
        base=float(np.sum(model*model,dtype='float64'))
        scores=dot/np.sqrt(np.maximum(local,base*.008)*base)
        _,score,_,(x,y)=cv2.minMaxLoc(scores)
        assert 0<=score<=1.0001,score
        out.append(dict(term=field,edge_correlation=round(float(score),3),
                        x=round(float(x+.5*model.shape[1]),2),
                        dy=round(float(y+.5*model.shape[0]-.5*band.shape[0]),2)))
    return out

def roi(x,r):
    l,t,w,h=max(0,round(r.left()*Z)),max(0,round(r.top()*Z)),round(r.width()*Z),round(r.height()*Z)
    return x[t:t+h,l:l+w]
def colored(shot):
    # Strongly chromatic columns in the upper, uncaptioned region. Ignore
    # luminous white practicals, the dark background and green type.
    h,w=shot.shape[:2]
    band=shot[round(h*.27):round(h*.61)]
    hsv=cv2.cvtColor(band,cv2.COLOR_BGR2HSV).astype('f')
    hue,chroma,value=cv2.split(hsv)
    strength=np.maximum(0,(value-58))*np.clip((chroma-40)/72,0,1)
    groups=(
      ((hue<9)|(hue>157)),((hue>97)&(hue<157)),
      ((hue>=9)&(hue<32)),((hue>=63)&(hue<=97)))
    scores=[round(float(strength[g].sum()/max(1,h*w)),4) for g in groups]
    return int(np.argmax(scores))+1,scores

def lamp_count(shot):
    h,w=shot.shape[:2]
    band=shot[round(.39*h):round(.51*h)].astype('f')
    row=np.max(band,axis=2).mean(axis=0)
    row=gaussian_filter1d(row,w/105)
    prominence=.21*float(np.ptp(row))
    peaks,_=find_peaks(row,prominence=prominence,distance=max(1,int(.092*w)))
    return len(peaks),[round(float(p/w),3) for p in peaks]
def word_color(pic,order,r):
    v=cards.phrase(order,122*r.width()/W,490)
    cx,cy=r.centerX(),r.top()+r.height()*.75
    scores={}
    for k in order:
        l,t,b,d=v.select(k).ink
        tile=roi(pic,bounds(cx+l-1,cy+t-1,cx+b+1,cy+d+1)).astype('f')
        blue,green,red=cv2.split(tile)
        good=(green-red>14)&(green-blue>27)&(green>120)
        scores[k]=int(np.count_nonzero(good))
    return max(scores,key=scores.get),scores
def script_color(pic):
    scores={}
    for k,(ink,x,y) in ui.typeset().items():
        l,t,r,b=ink.ink
        tile=roi(pic,bounds(x+l-2,y+t-2,x+r+2,y+b+2)).astype('f')
        blue,green,red=cv2.split(tile)
        scores[k]=int(np.count_nonzero((blue-green>27)&(blue-red>17)))
    return max(scores,key=scores.get),scores

def labels():
    # The witness list follows the edit decisions, rather than asking the
    # compositor which word it put on the screen.
    q={}
    for onset,order in ((cut.RAW_PLAY,cut.FULL),(cut.UP_PLAY,cut.UP),(cut.DOWN_PLAY,cut.DOWN)):
        for k,a,b in cut.cuts(order):
            for f in range(onset+a,onset+b):
                name='script' if onset==cut.RAW_PLAY else 'audition'
                q[f]=(name,k,order)
    for k,a,b in cut.cuts(cut.DOWN):
        for f in range(a,min(b,36)):q[1798+f]=('quiet',k,cut.DOWN)
    for f,k in ((694,'four'),(719,'four'),(720,'three'),(735,'three')):
        q[f]=('deletion',k,None)
    return q
TAPES={1165:cut.UP,1229:cut.UP,1315:cut.MID,1372:cut.MID,1437:cut.DOWN}
TRACK=labels()
CHECKS={f:(i,j) for f,i,j in windows()}
class Witness:
    def __init__(self,job):
        self.job=job
        self.captures={}
        self.events=[]
        self.tapes=[]
        self.counters=Counter()
        self.outliers=[]
    def count(self,key,frame,valid,extra):
        self.counters[key]+=1
        if not valid:self.outliers.append({'test':key,'frame':frame,'details':extra})
    def observe(self,f,pic):
        if f in CHECKS:
            i,j=CHECKS[f]
            yy=round(zone(i,f)[2]*Z)
            lo=min(TH-72,max(0,yy-36))
            strip=pic[lo:lo+72].copy()
            self.captures[i,j]=(f,strip,compare_ink(i,f,strip))
        if f in TAPES:
            order=TAPES[f]
            evidence=[]
            for k,(x,w) in splice.coords(order).items():
                shot=roi(pic,center(x,splice.TOP+splice.DEPTH*.5,w-14,splice.DEPTH-4))
                code,scores=colored(shot)
                expected=cut.TAKES[k].lights
                self.count('film_order',f,code==expected,(k,code,scores))
                evidence.append(dict(word=k,light_color=code,scores=scores))
            self.tapes.append(dict(frame=f,words=evidence))
        if f not in TRACK:return
        kind,k,order=TRACK[f]
        r=ui.stage_layout(f) if kind in ('script','deletion') else cards.plate_rect(f) if kind=='quiet' else audition.BASE
        shot=roi(pic,r)
        expected=cut.TAKES[k].lights
        code,scores=colored(shot)
        count,peaks=lamp_count(shot)
        self.count('light_color',f,code==expected,(code,expected,scores))
        self.count('light_count',f,count==expected,(count,expected,peaks))
        row=dict(frame=f,passage=kind,word=k,expected=expected,light_color=code,peaks=peaks)
        if kind in ('quiet','audition'):
            observed,amount=word_color(pic,order,r)
            self.count('caption',f,observed==k and amount[k]>0,(k,observed,amount))
            row.update(caption=observed,ink=amount)
        elif kind=='script' and f>=520:
            observed,amount=script_color(pic)
            self.count('script',f,observed==k and amount[k]>0,(k,observed,amount))
            row.update(script=observed,ink=amount)
        self.events.append(row)
    def finish(self):
        seen=sorted({i for i,j in self.captures})
        readings=[]
        if seen:
            board,c=layer((TW+6)*3+6,107*len(seen)+6,INK)
            for n,i in enumerate(seen):
                row=dict(line=label_text(i),images=[])
                for j in range(3):
                    if (i,j) not in self.captures:continue
                    f,strip,checks=self.captures[i,j]
                    xx=6+j*(TW+6)
                    yy=6+n*107
                    rgb=cv2.cvtColor(strip,cv2.COLOR_BGR2BGRA)
                    c.drawImage(dataimg(rgb),xx,yy)
                    s=min(c['edge_correlation'] for c in checks)
                    label(c,f'{f:04d}    {f/FPS:.2f} s    {s:.2f}',xx+5,yy+87,17,CANVAS)
                    row['images'].append(dict(frame=f,locations=checks))
                readings.append(row)
            jpg(PROOF/(self.job.name+'-reading.jpg'),board.makeImageSnapshot(),98)
        data=dict(file=self.job.output.name,observed=dict(self.counters),review=self.outliers,
                  tape_states=self.tapes,reading=readings,frames=self.events)
        dump(PROOF/(self.job.name+'-proof.json'),data)
        return dict(checks=data['observed'],exceptions=len(self.outliers),reading_rows=len(readings))
