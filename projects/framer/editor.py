"""Camera on the active editor state."""
from workspace import *
PX,PY=editor_pt(ARTICLE_X+ARTICLE_WIDTH/2,ARTICLE_Y+ARTICLE_WIDTH*9/32)
GATE=1920/(ARTICLE_WIDTH*PAGE_SCALE)
CAM_A=[
    (2.12,PX,PY,GATE),
    (2.43,PX,PY+41,3.019),
    (2.75,628.,486.,2.51),
    (3.40,641.,519.,2.535),
    (3.81,651.,527.,2.56),
    (4.11,652.,529.,2.577),
    (4.39,667.,527.,2.354),
    (4.84,800.,450.,1.2),
    (5.03,800.,450.,1.2),
    (5.25,906.,423.,1.52),
    (5.69,1330.,348.,3.975),
    (5.983,1376.,334.,4.35),
    (6.14,1364.,332.,4.17),
    (6.34,1316.,330.,3.47),
    (6.62,1306.,327.,3.41),
    (7.07,1227.,361.,4.465),
    (SWAP,1217.,372.,4.665)
]
CAM_B=[
    (SWAP,568.,561.,4.30),
    (8.57,568.,561.,4.22),
    (9.08,576.,566.,4.039),
    (9.36,661.,532.,2.955),
    (9.73,795.,454.,1.89),
    (10.13,800.,449.,1.83),
    (10.48,800.,445.,1.48),
    (10.73,800.,442.,1.245),
    (10.90,921.,388.,1.47),
    (11.32,1332.,129.,3.59),
    (11.615,1451.,82.,6.51),
    (11.89,1509.,51.5,10.062),
    (PRESENT,1517.,48.,11.47),
    (12.36,1418.,116.,5.32),
    (12.87,1389.,147.,4.59),
    (13.127,1412.,150.,5.085),
    (13.56,1441.,191.,7.14),
    (13.92,1448.,219.,17.7),
    (14.21,1449.,220.,21.18),
    (COMMIT,1449.,220.,21.77),
    (14.621,1451.,220.,20.863),
    (14.972,1438.,153.,6.103),
    (15.145,1431.,123.,5.79),
    (15.43,1416.,108.,6.63),
    (GO,1414.,95.,7.61),
    (15.893,1414.,95.,7.61)
]
def view(t):
    x,y,z=trace(CAM_A if t<SWAP else CAM_B,t).astype(float)
    return max(960/z,min(EW-960/z,x)),max(540/z,min(EH-540/z,y)),z
def point(t,x,y):
    a,b,z=view(t)
    return 960+(x-a)*z,540+(y-b)*z
def shot(c,t,with_cursor=True):
    state=State(t)
    c.clear(color(EDIT))
    x,y,z=view(t)
    frame(c,960,540,z,(x,y))
    origin(c,state,with_cursor)
    c.restore()
def still(t,width=640):
    result,c=sheet(width)
    shot(c,t)
    return pixels(result)
if __name__=='__main__':
    from argparse import ArgumentParser
    p=ArgumentParser()
    p.add_argument('-w',type=int,default=640)
    p.add_argument('-o',default='first-frame')
    p.add_argument('-t',type=float,nargs='+')
    args=p.parse_args()
    times=args.t or (2.12,2.77,3.72,4.14,4.87,5.75,6.09,6.51,7.17,7.241,9.76,10.69,11.93,12.76,14.48,15.59)
    out=S/args.o;out.mkdir(exist_ok=True)
    for t in times:
        guard.budget(PROJECT)
        encode(out/f'{t:.3f}.jpg',still(t,args.w))
