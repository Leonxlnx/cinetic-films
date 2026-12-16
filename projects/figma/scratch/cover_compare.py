"""Board for a single landscape still. Generate only small comparisons."""
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from controls import *
from render import Stage
import argparse

def wordmark(c,right=1840,bottom=1000,height=76):
    xf(c,right,bottom,height/224.)
    c.translate(-812,-432)
    identity('Figma Wordmark/Figma Wordmark (White)').render(c)
    c.restore()

def board(g,style):
    c=g.c
    bg,stops,_=court_layers(0.)
    rr(c,0,0,1920,1080,i=bg)
    gradient(c,0,0,1920,1080,stops,(300,-120),(1450,1250))
    g.paper(0,0,1.)
    x,y,r=1448.,435.,347.
    d=FIRST
    rev=style in 'EFGH'
    if rev:
        style=dict(zip('EFGH','ABCD'))[style]
        x,y,r=1467.,426.,342.
        d=(20.,34.,-43.)
    if style=='A':
        rr(c,-6,831,1932,22,i=CHALK)
        rr(c,1480,-6,22,845,i=CHALK)
        stamp(c,'OPEN',80,70,907 if rev else 874,341 if rev else 346,CHALK,-.015,.084)
        stamp(c,'COURT',54,428,974 if rev else 1080,347,CHALK,-.015,.084)
        txt(c,'Smart animate',78.,952.,105,CHALK,'Heavy',-.055,0)
    if style=='B':
        rr(c,-6,831,1932,22,i=CHALK)
        rr(c,1480,-6,22,845,i=CHALK)
        stamp(c,'SMART',81,70,847,345,CHALK,-.01,.077)
        stamp(c,'ANIMATE',56,426,977 if rev else 1081,351,CHALK,-.01,.077)
        badge(c,139.,950.,103,CHALK)
        txt(c,'Open Court',227.,950.,99,CHALK,'Heavy',-.055,0)
        d=(21.,34.,-3. if rev else -43.)
    if style=='C':
        rr(c,-6,831,1932,22,i=CHALK)
        rr(c,1480,-6,22,845,i=CHALK)
        badge(c,122.,94.,84,CHALK)
        txt(c,'Open Court',206.,95.,72,CHALK,'Heavy',-.053,0)
        stamp(c,'SERVE',52,166,963 if rev else 1088,611,CHALK,-.010,.084)
        txt(c,'Smart animate',78.,952.,105,CHALK,'Heavy',-.055,0)
    if style=='D':
        x,y,r=(1539.,641.,551.) if rev else (1506.,583.,600.)
        rr(c,-6,806,1932,20,i=CHALK)
        rr(c,1480,-6,20,826,i=CHALK)
        badge(c,131.,113.,91,CHALK)
        txt(c,'Open Court',216.,114.,83,CHALK,'Heavy',-.05,0)
        stamp(c,'SMART',75,211,631,264,CHALK,-.01,.076)
        stamp(c,'ANIMATE',57,489,801,264,CHALK,-.01,.076)
        d=(18.,39.,-7. if rev else -36.)
    shade(c,x,y,r)
    g.ball(x,y,r,ax=d[0],ay=d[1],az=d[2])
    if style=='D':
        wordmark(g.fg,294.,1000.)
        if rev:
            select(g.fg,x,y,r,6.8,1.)
            cursor(g.fg,1446.,429.,5.,1.,angle=-14.)
        else:cursor(g.fg,1290.,396.,5.3,1.,angle=-17.)
    else:
        wordmark(g.fg)
        select(g.fg,x,y,r,4.92,1.)
        cursor(g.fg,x+123.,y+44.,2.34,1.,angle=-13.)

def render(styles,width,out):
    stage=Stage(width,2,'gl')
    pictures=[]
    try:
        for index,style in enumerate(styles):
            guard.budget(ROOT)
            name=out/('choice-'+style+'.png')
            frame=stage.photo(lambda g,b:board(g,style),180/60/B)
            rgb=np.frombuffer(frame,dtype=np.uint8).reshape((stage.h,stage.w,3))
            bgr=cv.cvtColor(rgb,cv.COLOR_RGB2BGR)
            if not cv.imwrite(str(name),bgr):raise IOError(name)
            pictures.append(bgr)
    finally:
        stage.close()
    if len(pictures)!=4:return
    wall=np.full((2*stage.h+3*24,2*stage.w+3*24,3),235,dtype=np.uint8)
    for i,bgr in enumerate(pictures):
        x=24+(stage.w+24)*(i%2)
        y=24+(stage.h+24)*(i//2)
        wall[y:y+stage.h,x:x+stage.w]=bgr
    cv.imwrite(str(out/'wall.png'),wall)
    cv.imwrite(str(out/'strip.png'),cv.resize(wall,(676,396),interpolation=cv.INTER_AREA))
if __name__=='__main__':
    a=argparse.ArgumentParser()
    a.add_argument('--width',type=int,default=640)
    a.add_argument('--styles',default='ABCD')
    a.add_argument('--out',default='covers')
    args=a.parse_args()
    folder=S/args.out
    folder.mkdir(exist_ok=True)
    render(args.styles,args.width,folder)
