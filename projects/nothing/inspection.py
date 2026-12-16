"""Decoded-picture review tools for the director. No source pixels in the final checks."""
from common import *
import numpy as np
from PIL import Image,ImageDraw
import json
from collections import defaultdict
import cv2
cv2.setNumThreads(1)

def at(start,interval=1,n=7):
    return [start+i*interval for i in range(n)]
def around(frame,step=1,n=7):
    return at(frame-3*step,step,n)
def cuts(*frames,step=1):
    return [around(k,step) for k in frames]

SHEETS={
    'capture':cuts(57,91,166,169,338,387),
    'type':[at(392,5),at(428,5),at(456,6),at(493,6),at(571,5),at(601,4),around(623)],
    'review':[around(660,3),around(700),around(721,4),around(765,3),around(800,3),around(872),around(898)],
    'paper':[around(900),at(903,5),at(927,4),at(997,3),at(1015,4),at(1067,5),around(1095)],
    'relief':[at(1115,7),around(1182),at(1204,7),around(1265),at(1287,7),around(1350),around(1427)],
    'feed':cuts(1518,1575,1660,1726,1787,1800),
    'turn':[at(f,4) for f in [1800,1828,1856,1884,1912,1940,1968,1996]],
    'reverse':[around(2050),at(2055,5),at(2175,6),around(2222),at(2228,6),at(2301,9),around(2363)],
    'sign':[at(2363,8),at(2411,5),at(2440,6),at(2479,7),at(2523,6),at(2557,5),around(2588)]
}

class Boards:
    def __init__(self,prefix,first,end,keys=None):
        self.prefix=prefix
        self.need=defaultdict(list)
        self.pages={}
        w,h=239,134
        self.width=w;self.height=h
        step=h+21
        for key,rows in SHEETS.items():
            if keys is not None and key not in keys:continue
            show=[r for r in rows if any(first<=f<end for f in r)]
            if not show:continue
            sheet=Image.new('RGB',(7*(w+1),len(show)*step),(28,31,37));pen=ImageDraw.Draw(sheet)
            self.pages[key]=sheet
            for y,row in enumerate(show):
                for i,frame in enumerate(row):
                    if not first<=frame<end:continue
                    xp=i*(w+1);yp=y*step
                    pen.text((xp+5,yp+h+3),f'{frame:04d}   {frame/60.:6.3f}s',fill=(219,226,240))
                    self.need[frame].append((key,xp,yp))
    def add(self,frame,rgb):
        if frame not in self.need:return
        tile=Image.fromarray(rgb).resize((self.width,self.height),Image.Resampling.LANCZOS)
        for key,x,y in self.need[frame]:
            self.pages[key].paste(tile,(x,y))
    def finish(self):
        for key,page in self.pages.items():
            page.save(P/f'{self.prefix}-moves-{key}.jpg',quality=96,subsampling=0)
        self.pages.clear()

def rectify(rgb,frame,w=124,h=77):
    # Four points on the outside of the actual rigid print define a projective
    # transform. Crop away the margins in millimetres. No bird pixels are used
    # to estimate or stabilize this transform.
    from motion_rig import sheet,CW,CH
    item=sheet(frame)
    height,width=rgb.shape[:2]
    xy=item.points[[2,3,1,0]]*[width/1920.,height/1080.]-.5
    L=.5*(69.6-CW);R=.5*(69.6+CW)
    T=.5*(42.96-CH)+1.15
    B=.5*(42.96+CH)+1.15
    field=np.array([(L,T),(R,T),(R,B),(L,B)])*[w/69.6,h/42.96]-.5
    matrix=cv2.getPerspectiveTransform(xy.astype('f4'),field.astype('f4'))
    crop=cv2.warpPerspective(rgb,matrix,(w,h),flags=cv2.INTER_LINEAR)
    return item,crop

class AngularRead:
    """Infer the best matching original view independently from the decoded image."""
    def __init__(self,prefix):
        self.prefix=prefix;self.rows=[];self.best={}
        self.refs=None
        folder=D/'print'
        sources=[folder/f'view-{i:02d}.jpg' for i in range(12)]
        if all(x.exists() for x in sources):
            refs=[]
            for source in sources:
                im=cv2.imread(str(source),cv2.IMREAD_REDUCED_COLOR_8)
                rgb=cv2.cvtColor(im,cv2.COLOR_BGR2RGB)
                crop=cv2.resize(rgb,(124,77),interpolation=cv2.INTER_AREA)
                refs.append(self.feature(crop))
            self.refs=np.stack(refs)
    @staticmethod
    def feature(crop):
        # Remove neutral illumination and the narrowest periodic surface detail.
        x=cv2.GaussianBlur(crop,(3,3),.65)[3:-3,3:-3].astype('f4')
        x-=x.mean(axis=2,keepdims=True)
        x-=x.mean(axis=(0,1),keepdims=True)
        x=x.ravel()
        return x/max(1e-8,np.sqrt(np.dot(x,x)))
    def add(self,frame,rgb):
        if self.refs is None or not(1800<=frame<=2016 or 2269<=frame<=2362):return
        item,crop=rectify(rgb,frame)
        ref=self.refs@self.feature(crop)
        best=int(np.argmax(ref))
        stable=bool(abs(item.index-item.slot)<.33)
        result=dict(frame=frame,yaw=round(float(item.angle),4),target=round(item.index,4),expected=item.slot,observed=best,
                    stable=stable,similarity=round(float(ref[best]),5))
        self.rows.append(result)
        if stable and 1882<=frame<=1949 and best==item.slot:
            if best not in self.best or ref[best]>self.best[best][0]:
                self.best[best]=(ref[best],frame,crop.copy(),item.angle)
    def finish(self):
        if not self.rows:
            return dict(available=False)
        stable=[r for r in self.rows if r['stable']]
        missed=[r for r in stable if r['expected']!=r['observed']]
        least=min(r['similarity'] for r in stable)
        summary=dict(available=True,inspected=len(self.rows),stable=len(stable),mismatches=len(missed),
                     stable_worst_similarity=least,observed_views=sorted(self.best))
        data=dict(summary=summary,mismatches=missed,observations=self.rows)
        (P/f'{self.prefix}-playback.json').write_text(json.dumps(data,indent=2),encoding='utf8')
        page=Image.new('RGB',(4*266,3*187),(28,31,37));pen=ImageDraw.Draw(page)
        for i,(v,f,im,angle) in self.best.items():
            x=266*(i%4);y=187*(i//4)
            tile=Image.fromarray(im).resize((264,164),Image.Resampling.LANCZOS)
            page.paste(tile,(x,y))
            pen.text((x+5,y+167),f'{i+1:02d}   f{f}   {angle:+.1f} deg   match {v:.3f}',fill=(219,226,240))
        page.save(P/f'{self.prefix}-angles.jpg',quality=97,subsampling=0)
        return summary

def grain_probe(rgb,frame):
    """Texture amplitude in two blank parts of the tilted stock, decoded."""
    item,crop=rectify(rgb,frame,1024,632)
    output=[]
    for box in [(39,112,148,280),(850,379,963,528)]:
        x0,y0,x1,y1=box
        sample=crop[y0:y1,x0:x1,:].astype('f4')
        luma=(.2126*sample[:,:,0]+.7152*sample[:,:,1]+.0722*sample[:,:,2]).astype('f4')
        fine=luma-cv2.GaussianBlur(luma,(9,9),1.43)
        medium=cv2.GaussianBlur(luma,(9,9),1.83)-cv2.GaussianBlur(luma,(29,29),6.1)
        output.append(dict(x=x0,y=y0,fine_rms=round(float(fine.std()),4),
                       medium_rms=round(float(medium.std()),4),range=[round(float(luma.min()),3),round(float(luma.max()),3)]))
    return dict(frame=frame,angle=round(float(item.angle),4),patches=output)


class Correspondence:
    """Compare visible anchors in compressed pictures at their true pixels."""
    pairs=[
        (56,57,994,499,'eye and iris'),
        (622,623,764,739,'review index'),
        (899,900,1032,540,'Print'),
        (1094,1095,961,540,'ink and lens'),
        (1349,1350,1081,471,'clear coat'),
        (1517,1518,960,515,'leading edge'),
        (2362,2363,583,675,'eye and flight')
    ]
    def __init__(self,prefix):
        self.prefix=prefix
        self.required={f for l,r,x,y,id in self.pairs for f in (l,r)}
        self.cells={};self.masks={}
    def add(self,f,rgb):
        if f not in self.required:return
        h,w=rgb.shape[:2];s=w/1920.
        row=next(i for i in self.pairs if f in i[:2])
        x,y=row[2:4]
        cx=round(x*s);cy=round(y*s)
        self.cells[f]=rgb[cy-92:cy+92,cx-245:cx+245].copy()
        if f in (56,57):box=(981,470,1022,508)
        elif f in (622,623):box=(590,714,630,773)
        elif f in (899,900):box=(943,496,1122,586)
        else:return
        l,t,r,b=map(lambda x:round(s*x),box)
        pixels=rgb[t:b,l:r].astype('i2')
        if f in (56,57):mask=pixels.min(-1)>219
        elif f in (622,623):mask=(pixels[:,:,0]-pixels[:,:,2]>91)&(pixels[:,:,0]>157)&(pixels[:,:,1]<196)
        else:mask=pixels.max(-1)<99
        if not mask.any():return
        iy,ix=np.where(mask)
        c=[float((l+ix.mean()+.5)/s),float((t+iy.mean()+.5)/s)]
        self.masks[f]=(mask,c)
    def finish(self):
        data={}
        page=Image.new('RGB',(982,207*len(self.pairs)),(24,29,39))
        draw=ImageDraw.Draw(page)
        for i,(before,after,x,y,key) in enumerate(self.pairs):
            y0=i*207
            note=''
            if before in self.masks and after in self.masks:
                ma,ca=self.masks[before];mb,cb=self.masks[after]
                delta=[b-a for a,b in zip(ca,cb)]
                iou=float((ma&mb).sum()/(ma|mb).sum())
                data[key]=dict(before=before,after=after,center_before=ca,center_after=cb,
                               offset=delta,overlap=iou)
                note=f'   center change ({delta[0]:+.2f}, {delta[1]:+.2f}) px'
            for j,f in enumerate((before,after)):
                page.paste(Image.fromarray(self.cells[f]),(492*j,y0))
            draw.text((6,y0+187),f'{key}   {before}  /  {after}'+note,fill=(216,225,240))
        page.save(P/f'{self.prefix}-carries.jpg',quality=98,subsampling=0)
        return data
