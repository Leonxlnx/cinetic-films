"""Measure registration of the same words on either side of an internal handoff."""
from blurstudy import *
from PIL import Image,ImageDraw
import cv2 as cv
cv.setNumThreads(1)
def analyze():
    scene=Detail(304)
    reports=[]
    tests=[
        (319,399,498,'f',lambda:scene.kinetic(PULL),lambda:scene.entry(PULL)),
        (319,746,540,'or',lambda:scene.kinetic(PULL),lambda:scene.entry(PULL)),
        (319,1120,549,'th',lambda:scene.kinetic(PULL),lambda:scene.entry(PULL)),
        (319,1546,711,'comma',lambda:scene.kinetic(PULL),lambda:scene.entry(PULL)),
        (932,829,540,'dot',lambda:scene.app(932./60.-.00002),lambda:scene.app(932./60.)),
        (1035,466,371,'Friday',lambda:scene.app(17.25),lambda:Pick.frame(scene,.0)),
        (1035,367,125,'Okay',lambda:scene.app(17.25),lambda:Pick.frame(scene,.0)),
        (1035,1451,821,'change',lambda:scene.app(17.25),lambda:Pick.frame(scene,.0)),
        (1575,636,402,'day',lambda:Pick.frame(scene,9.),lambda:scene.resolve(.0)),
        (1575,432,948,'Studio',lambda:Pick.frame(scene,9.),lambda:scene.resolve(.0)),
    ]
    w,h=scene.crop
    sheet=Image.new('RGB',(3*w,(h+17)*len(tests)),(27,30,39))
    pen=ImageDraw.Draw(sheet)
    for j,(f,x,y,label,left,right)in enumerate(tests):
        budget(ROOT)
        scene.zone(x,y)
        plates=[]
        for k,fn in enumerate((left,right)):
            raw=fn().read(components=3,alignment=1)
            img=Image.frombytes("RGB",scene.sz,raw)
            sheet.paste(img,(k*w,j*(h+17)))
            plates.append(cv.cvtColor(np.array(img),cv.COLOR_RGB2GRAY))
        u,v=plates
        guess=np.eye(2,3,dtype='f4')
        try:quality,delta=cv.findTransformECC(u,v,guess,cv.MOTION_TRANSLATION,(cv.TERM_CRITERIA_EPS|cv.TERM_CRITERIA_COUNT,60,.0001))
        except cv.error:quality,delta=.0,guess
        dx,dy=delta[:,2]
        diff=np.abs(np.int16(v)-u)
        overlay=np.uint8(np.clip(4*diff,0,255))
        abs_mae=round(float(diff.mean()),3)
        lowpass=round(float(np.mean(abs(cv.GaussianBlur(np.float32(u)-v,(13,13),2.6)))),3)
        px,py=2*w,j*(h+17)
        sheet.paste(Image.fromarray(overlay),(px,py))
        pen.text((5,py+h+1),f'F{f}   {label}   Delta x {dx:.3f} y {dy:.3f}   ECC {quality:.5f}',fill='white')
        print(f,label,round(float(dx),3),round(float(dy),3),round(quality,5),abs_mae,lowpass)
        reports.append(dict(frame=f,label=label,x=x,y=y,dx=float(dx),dy=float(dy),ecc=float(quality),mae=abs_mae,lowpass=lowpass))
    sheet.save(V/'registration.png')
    save(V/'registration.json',dict(steps=reports,method='Native crop, same instant, x and y image registration by ECC translation between the two render paths. Last column displays 4 times the absolute grayscale difference.'))
if __name__=='__main__':analyze()

