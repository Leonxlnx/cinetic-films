"""Camera test for the hand-off from the selected ball to Prototype."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import prototype as story
from prototype import *
from edit import frame
from render import Stage
import csv

def alternate(g,b,extra=1):
    a=Cam(1476,477,1.207)
    hero=Cam(960,513,.826)
    p=glide(b,4.27,6.19)
    f=ramp(b,5.3,8.35)
    cam=a.mix(hero,p).mix(Cam(979,540,.78),f)
    cam=cam.mix(Cam(869,495,.407),ease(b,6.16,7.42))
    focus=ease(b,7.14,8.18,1.51)
    turn=glide(b,9.3,10.96)
    if extra==1:
        cam=cam.mix(Cam(-694,705,1.283),focus)
        lift=focus*(1.-turn)
        yy=(540.-UI*cam.z*286.)*lift
    elif extra==2:
        cam=cam.mix(Cam(456,497,.497),focus)
        lift=focus*(1.-turn)
        yy=-8.*lift
    elif extra==3:
        cam=cam.mix(Cam(-777,531,.979),focus)
        lift=focus*(1.-turn)
        yy=(540.-UI*cam.z*279.)*lift
    cam=cam.mix(Cam(2428,122,1.19),turn)
    cam=cam.mix(Cam(2449,129,1.235),ramp(b,10.86,12.58))
    proto=g.center>=11.16
    g.rack=.58*ramp(b,9.95,10.96)
    if extra==1:g.rack+=.86*lift
    if extra==3:g.rack+=.61*lift
    canvas(g,cam,b,False,True,proto)
    if b<10.22:
        xx,_=cam.at(-1505,0)
        if xx+UI*cam.z*290>0:rail(g.fg,xx,yy,UI*cam.z)
        xx,yy=cam.at(968,1602)
        if yy<1180:toolbar(g.fg,xx,yy,UI*cam.z)
    x,y=cam.at(PANEL_X+632.*(1.-ramp(b,5.47,7.42)),PANEL_Y)
    if x<1920:
        u=UI*cam.z
        panel(g.fg,x,min(y,0.),u,b,proto)
    tab=(PANEL_X+UI*126.,PANEL_Y+65.*UI)
    pos=curve_path(b,[(3.8,1548,505),(4.34,1548,505),(5.9,1580,545,-10),(6.88,1663,555,-30),(8.58,2098,360,36),(9.05,2109,348),(11.03,*tab,89),(11.42,*tab),(12.48,tab[0]+37,tab[1]+24,-5)])
    pulse_click(g,cam,b,[4,11.16],pos,1.18)

def sheet():
    basis=story.to_prototype
    stage=Stage(640,1,'gl')
    moments=[6.60,7.46,8.52,10.02]
    matx=np.zeros((4*209,4*368,3),np.uint8)
    try:
        for i in range(4):
            story.to_prototype=basis if i==0 else lambda g,b:alternate(g,b,i)
            for k,beat in enumerate(moments):
                guard.budget(ROOT)
                data=np.frombuffer(stage.photo(frame,beat),np.uint8).reshape((360,640,3))
                matx[209*i:209*i+203,368*k:368*k+360]=cv.resize(data,(360,203),interpolation=cv.INTER_AREA)
                if k==2:cv.imwrite(str(S/('rail-%d.png'%i)),data[:,:,::-1])
    finally:stage.close()
    cv.imwrite(str(S/'rail-choices.png'),matx[:,:,::-1])

def peaks():
    rows=list(csv.DictReader((S/'third-assembly-check'/'delta.csv').read_text().splitlines()))
    d=np.array([float(r['delta']) for r in rows])
    z=np.convolve(d,np.hanning(11)/np.hanning(11).sum(),'same')
    dec=sorted([j for j in range(1,len(z)-1) if z[j]>z[j-1] and z[j]>z[j+1] and z[j]>2.],key=lambda j:-z[j])
    out=[]
    for j in dec:
        if not any(abs(j-k)<24 for k in out):out.append(j)
    print('motion',[(round(j/60.,2),round(z[j],1)) for j in sorted(out)])
    print('intervals',np.round(np.percentile(np.diff(sorted(out))/60,[20,50,80,95]),2))

if __name__=='__main__':
    peaks()
    sheet()
