"""Audit every displayed control frame in the two response close-ups and transport.

Native and small masks are measured independently from the H.264 decode. Only
the full, visible control belongs in this check. Macro crops are deliberately
the surfaces of the graphic, and the two state changes are transitional poses.
"""
from film import *
from PIL import Image,ImageDraw,ImageFont
from collections import Counter
import witness

SECTIONS=[(1391,1471),(1578,1626),(1754,2073)]
RELAYS=[(1911,1925),(1998,2010)]
def wanted(f):
    if any(a<=f<b for a,b in RELAYS):return 'changing'
    if 1925<=f<1998:return 'play'
    return 'pause'
def limits(f):
    a=edges(f)
    low=np.floor(np.min(a,axis=0)-17)
    high=np.ceil(np.max(a,axis=0)+17)
    lo=np.maximum([0,0],low)
    hi=np.minimum([W,H],high)
    return int(lo[0]),int(lo[1]),int(hi[0]),int(hi[1])
def detect(cv2,im,f,scale,probe_rows=None):
    h,w=im.shape[:2]
    base=lambda bounds,k:(max(0,int(np.floor(bounds[0]*k))),int(np.ceil(bounds[1]*k)))
    l,t,r,b=limits(f)
    x0,x1=base((l,r),w/W);y0,y1=base((t,b),h/H)
    roi=im[y0:y1,x0:x1]
    if f<1718:
        # The white plane and black editorial lettering are achromatic.
        m=cv2.cvtColor(roi,cv2.COLOR_RGB2HSV)
        mask=cv2.inRange(m,(0,57,90),(179,255,255))
        if probe_rows is not None:
            from response import observation
            probe_rows[f]=observation(mask,x0,y0,h,w,f)
    else:
        mask=cv2.inRange(roi,(87,0,0),(255,255,255))
    n,labels,stats,centers=cv2.connectedComponentsWithStats(mask,connectivity=8)
    if n==1:return dict(kind='none',confidence=0)
    largest=max(stats[1:,cv2.CC_STAT_AREA])
    good=[i for i in range(1,n) if stats[i,cv2.CC_STAT_AREA]>=largest*.16]
    good.sort(key=lambda i:stats[i,0])
    if len(good)==1:
        rid=good[0];x,y,ww,hh,area=stats[rid]
        spans=[]
        for u in (.21,.79):
            group=labels[:,x+int(u*ww)]==rid
            ys=np.flatnonzero(group)
            spans.append(int(ys[-1]-ys[0]+1) if len(ys) else 0)
        taper=round(spans[1]/max(spans[0],1),3)
        return dict(kind='play' if taper<.59 else 'connected',taper=taper,area=int(area))
    if len(good)==2:
        left,right=[stats[i] for i in good]
        gap=int(right[0]-left[0]-left[2])
        ratio=round(float(min(left[3],right[3])/max(left[3],right[3])),3)
        return dict(kind='pause' if gap>=1 and ratio>.72 else 'parting',gap=gap,height_ratio=ratio,
                    area=[int(left[4]),int(right[4])])
    return dict(kind='fragment',count=len(good))
def mini(rows,label):
    groups=sorted(rows.keys())
    width=390
    line=234
    height=(len(groups)+2)//3*line+2
    panel=Image.new('RGB',(3*(width+4)+4,height),'#242428')
    pen=ImageDraw.Draw(panel);face=ImageFont.truetype(str(A/'Inter.ttf'),11)
    for i,f in enumerate(groups):
        x=(i%3)*(width+4)+4;y=(i//3)*line
        panel.paste(rows[f],(x,y))
        pen.text((x+3,y+218),f'{f}   {f/60:5.2f}s','#d9d3ff',font=face)
    panel.save(P/f'{label}-response.jpg',quality=96,subsampling=0)
def tiny(rows,label):
    groups=sorted(rows.keys());width=192;line=126
    height=math.ceil(len(groups)/6)*line+2
    panel=Image.new('RGB',(6*(width+3)+3,height),'#242428')
    pen=ImageDraw.Draw(panel);face=ImageFont.truetype(str(A/'Inter.ttf'),11)
    for i,f in enumerate(groups):
        x=(i%6)*(width+3)+3;y=(i//6)*line
        panel.paste(rows[f],(x,y))
        pen.text((x+3,y+108),str(f),'#d9d3ff',font=face)
    panel.save(P/f'{label}-small.jpg',quality=96,subsampling=0)
def exam(rows,label):
    """Every transport frame, including the 26 in-between silhouettes.

    The upper crop is taken from the native decode, the smaller one from
    the complete 192 px picture. Crop before enlarging the latter to show
    exactly what low-resolution sampling or an intruding cursor can do.
    """
    face=ImageFont.truetype(str(A/'Inter.ttf'),12)
    title=ImageFont.truetype(str(A/'Inter.ttf'),15)
    col,row=207,258
    width=8*col+12
    panel=Image.new('RGB',(width,4*row+104),'#212125')
    pen=ImageDraw.Draw(panel)
    for k,(cut,head) in enumerate(((1910,'Pause     31.85 s'),(1997,'Play     33.30 s'))):
        y0=8+k*(row*2+46)
        pen.text((10,y0),head,'#F9FAFB',font=title)
        pen.text((202,y0+2),'Top row in each image from the full decode. Lower detail enlarged from a 192 px wide rendition.','#DADADF',font=face)
        for i in range(16):
            f=cut+i
            a,b=rows[f]
            x=i%8*col+8;y=y0+28+i//8*row
            panel.paste(a,(x,y))
            panel.paste(b,(x,y+152))
            ink='#FFB964' if f==cut+1 else '#DADEE8'
            pen.text((x+4,y+235),f'{f}   {f/60:5.2f}s',ink,font=face)
    panel.save(P/f'{label}-transport.png')
def crop_transport(image,width,height):
    source=Image.fromarray(image)
    ox=round(width*.5);oy=round(height*642/H)
    if width>192:
        # The 1080p shot is 900 by 675 around the midline, letterboxed by
        # its own black field. Do not bend the component to fit a tile.
        sw=round(450*width/W);sh=round(sw*.75)
        box=(ox-sw,oy-sh,ox+sw,oy+sh)
        return source.crop(box).resize((200,150),Image.Resampling.LANCZOS)
    dx=50;dy=20
    return source.crop((ox-dx,oy-dy,ox+dx,oy+dy)).resize((200,80),Image.Resampling.NEAREST)
def grade(rows):
    refined=[]
    for f,r in rows.items():
        if not refined or f!=refined[-1][1]+1 or r['kind']!=refined[-1][2]:refined.append([f,f,r['kind']])
        else:refined[-1][1]=f
    errors=[f for f,r in rows.items() if wanted(f)!='changing' and wanted(f)!=r['kind']]
    credible=[(f,r) for f,r in rows.items() if wanted(f)=='pause' and r['kind']=='pause']
    taper=[(f,r) for f,r in rows.items() if wanted(f)=='play' and r['kind']=='play']
    return dict(frames=len(rows),stable=sum(wanted(f)!='changing' for f in rows),
          errors=errors,observed=refined,minimum_gap=min([(r['gap'],f) for f,r in credible],default=()),
          maximum_taper=max([(r['taper'],f) for f,r in taper],default=()))
def check(path,label,arrays=None):
    info=probe(path)['streams'][0] if arrays is None else dict(width=1920,height=1080)
    w,h=info['width'],info['height']
    frames=[f for a,b in SECTIONS for f in range(a,b)]
    images=arrays if arrays is not None else witness.decoded_frames(path,w,h,SECTIONS)
    sizes=[(w,h),(390,219),(192,108)]
    catalog={str(width):{} for width,_ in sizes}
    study={str(width):{} for width,_ in sizes}
    cv2=cv();views={};thumbs={};count=0;turns={}
    picks=[1416,1449,1455,1587,1589,1604,1759,1761,1846,1848,1851,1908,
           1911,1916,1920,1925,1953,1975,1997,2002,2006,2012,2042,2065]
    for f,im in zip(frames,images,strict=True):
        if not count%128:guard.budget(D,10)
        for width,height in sizes:
            scaled=im if w==width else cv2.resize(im,(width,height),interpolation=cv2.INTER_AREA)
            catalog[str(width)][f]=detect(cv2,scaled,f,width/W,study[str(width)])
            if f in picks and width==390:views[f]=Image.fromarray(scaled).copy()
            if f in picks and width==192:thumbs[f]=Image.fromarray(scaled).copy()
            if (1910<=f<1926 or 1997<=f<2013) and width in (w,192):
                turns.setdefault(f,[]).append(crop_transport(scaled,width,height))
        count+=1
    assert count==len(frames)
    mini(views,label);tiny(thumbs,label);exam(turns,label)
    results={k:grade(v) for k,v in catalog.items()}
    save(N/f'{label}-observed.json',catalog)
    save(N/f'{label}-readback.json',study)
    save(N/f'{label}-recognition.json',results)
    for width,test in results.items():
        print('contour',width,'displayed frames',test['frames'],'stable',test['stable'],'alerts',test['errors'][:20],
              'gap',test['minimum_gap'],'taper',test['maximum_taper'],flush=True)
    return results
def coupling(program,label,inverse=None):
    from music import analyze_rails
    base=processed('A')
    decoded=analyze_rails(program)
    records=[]
    # Restrict to the part of the ad where the music is heard on its own.
    for j,key in enumerate(('outer_width','pinch')):
        a,b=round(1393*500/60),round(1716*500/60)
        ref=base[j,1,a:b].astype('f8')
        measured=decoded[j,1,a:b].astype('f8')
        score=[]
        for lag in range(-10,11):
            score.append(np.corrcoef(ref[12:-12],measured[12+lag:-12+lag])[0,1])
        peak_lag=2*(int(np.argmax(score))-10)
        records.append(dict(name=key,correlation=round(float(score[10]),5),best_lag_ms=peak_lag,
                             region_frames=[1393,1716]))
    save(N/f'{label}-response-correlation.json',records)
    if inverse is not None:
        import response
        inverse['display_response']=response.audit(N/f'{label}-readback.json',decoded,label)
    print('Data audit',records,flush=True)
    return records
if __name__=='__main__':
    check(D/'final.mp4','final')
