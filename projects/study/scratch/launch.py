from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
import conversation as shot,chat
from paper import *
BASE=shot.attraction
A=2468.-shot.X0
TAIL=591.-shot.X0+width(chat.PROMPT.split('hypotenuse')[0],63.,'Text',-.017)-.017*63.
def goal(x,zoom):
    return 1564.-A*zoom if x is None else x-A*zoom
def position(t):
    a,b,c=BASE(t)
    return t,a+A*c,b,c
def swing(t,style):
    at=7.804
    if t<at or t>=9.947:return BASE(t)
    finish=position(9.17)
    together=(9.031,1726.,758.,.799)
    if style==4:
        target=1304.;z=2.084
        begin=[position(at),(8.064,2314.,562.,1.037),
            (8.279,1768.,572.,.813),(8.391,1584.,564.,1.175),
            (8.565,target+3.,547.,z-.038)]
    elif style==5:
        target=1176.;z=4.412
        begin=[position(at),(8.062,2281.,564.,1.075),
            (8.238,1804.,575.,.858),(8.396,1497.,553.,2.46),
            (8.573,target+6.,535.,z-.058)]
    else:
        target=1537.;z=(target-64.)/(A-TAIL+132.)
        begin=[position(at),(8.059,2255.,557.,1.183),
               (8.183,1859.,568.,1.094),(8.401,target+6.,545.,z-.009)]
    keys=[*begin,(8.716,target,541.,z),(8.822,target+.35,541.,z),
          (8.928,1484. if style!=6 else 1654.,624.,1.319 if style!=6 else .947),
          together,finish,position(9.42),position(9.947)]
    a,b,z=hermite(t,keys)
    return a-A*z,b,z
def arc(t,style=0):
    if not style or t<7.713 or t>=9.947:return BASE(t)
    if style>=4:return swing(t,style)
    h=(1581.-91.)/(A-TAIL)
    start=(7.713,*BASE(7.713))
    settle=[(9.42,*BASE(9.42)),(9.947,*BASE(9.947))]
    if style==1:
        points=[start,(7.811,54.,542.,1.242),
                (8.218,goal(1927.,1.25),553.,1.25),
                (8.466,goal(1565.,h-.017),551.,h-.017),
                (8.698,goal(1581.,h),548.,h),
                (8.823,goal(1581.,h),548.,h),
                (8.981,goal(1698.,.959),611.,.959),
                (9.17,*BASE(9.17)),*settle]
    elif style==2:
        points=[start,(7.819,53.,542.,1.242),
                (8.194,goal(2101.,1.046),548.,1.046),
                (8.394,goal(1552.,1.874),547.,1.874),
                (8.548,goal(1194.,3.174),533.,3.174),
                (8.709,goal(1132.,3.219),531.,3.219),
                (8.83,goal(1134.,3.221),536.,3.221),
                (8.995,goal(1485.,1.374),624.,1.374),
                (9.17,*BASE(9.17)),*settle]
    elif style==3:
        points=[start,(7.82,58.,540.,1.242),
               (8.074,goal(2220.,.988),562.,.988),
               (8.301,goal(1739.,.822),570.,.822),
               (8.511,goal(1551.,1.52),574.,1.52),
               (8.716,goal(1275.,2.025),548.,2.025),
               (8.815,goal(1278.,2.026),548.,2.026),
               (9.063,goal(1698.,.859),672.,.859),
               (9.17,*BASE(9.17)),*settle]
    return hermite(t,points)
def render(c,value):
    mode,q=value
    shot.attraction=lambda t:arc(t,mode)
    try:shot.first(c,q)
    finally:shot.attraction=BASE
if __name__=='__main__':
    print('tail',TAIL,A)
    rows=[]
    for mode in [4,5,6]:
        row=[]
        for t in [8.263,8.398,8.608,8.791,8.88,8.963,9.021,9.093]:
            guard.budget(PROJECT)
            s,c=sheet(512)
            render(c,(mode,t))
            image=cv.resize(pixels(s),(256,144),interpolation=cv.INTER_AREA)
            row.append(cv.copyMakeBorder(image,1,1,1,1,cv.BORDER_CONSTANT,value=(53,53,52)))
        rows.append(np.hstack(row))
    encode(S/'launch-b.png',np.vstack(rows))
