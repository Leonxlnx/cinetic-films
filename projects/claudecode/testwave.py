"""Independent still designs for an opening, topography and an interface."""
from soundprint import *
def lockup(c,y=530):
    c.icon('star',712,y,91,CORAL)
    c.type('Claude Code',1024,y,86,'F8F7F1',weight=490,track=-.042)
def look(c,a,n):
    c.start(0)
    if n==0:
        c.world('121112','32201B',lamp=(930,445,1210,760))
        a.light(y=585,gap=343,fade=370,width=830,height=410,depth=540,pitch=18.,fan=215,yaw=-4.,drift=.086,tint=.58,count=18)
        lockup(c)
    elif n==1:
        c.world('151415','392922',lamp=(890,490,710,760))
        a.light(y=510,gap=370,fade=290,width=870,height=486,depth=840,pitch=-25.,fan=315,yaw=2.,
                drift=-.098,tint=.4,count=29,dark='241816',mid='5F342D',hot='E46743',lip='FFB879',wire=.38)
        lockup(c)
    elif n==2:
        c.world('121010','422019',lamp=(460,265,1510,900))
        a.light(x=770,y=755,gap=0.,fade=.1,width=2900,height=400,depth=1140,pitch=24.,roll=-11.,yaw=-28.,
                offset=.61,reach=.3,blur=.13,soften=.24,drift=-.27,tint=.46,count=25,spread=280.,highlight=425.)
        c.lens((.21,1.,650,14.))
    elif n==3:
        c.world('100D0C','411510',lamp=(1050,495,1200,840))
        a.light(x=880,y=530,gap=0.,fade=.01,width=1510,height=535,depth=740,pitch=13.,roll=2.,yaw=24.,
                offset=.51,reach=.45,blur=.0,soften=.61,drift=.068,tint=.64,count=53,wire=1.,edge=1.44,
                dark='462120',mid='91523F',hot='F69A72',lip='FFCA9A')
    elif n==4:
        c.world('151414','31241F')
        a.light(x=X,y=Y,gap=0.,fade=.01,width=1650,height=695,depth=700,pitch=10.,roll=-2.,yaw=10.,
                offset=.51,reach=.39,blur=.09,soften=.6,drift=.09,tint=.7,count=11,wall=1.,aperture=164.,decay=.04)
        c.type('Build in your terminal',X,535,79,weight=475)
    elif n==5:
        c.world('F7F5EF',shade=0.,grain=.003)
        a.ui(.51)
        c.type('Miami Spice',160,154,44,INK,align='left',weight=495)
        c.type('Grumplefunk',160,210,29.4,'76726A',align='left',weight=420)
        c.mono('00:04.93',1430,172,46,INK,weight=410)
        c.mono('/ 00:09.67',1652,174,31,'79756C')
        c.dot(X,893,115,INK)
        c.icon('pause',X,893,55,PAPER)
        c.icon('back',825,893,44,INK)
        c.icon('repeat',1095,893,44,INK)
    elif n==6:
        c.world('F0EDE7','FFFDF8')
        c.use(stage(920,568,3.8,14.,8.,1.,2400.,964,520))
        a.ui(.5,polish=.35,drag=1.,stretch=.48)
    else:
        c.world('201F1F','332723')
        a.light(y=540,width=1590,height=260,gap=0.,fade=.001,depth=0.,count=1,drift=0.,pitch=0.,
                offset=.5,reach=.5,blur=.009,soften=.0,tint=.7,highlight=1160.,spread=314.,edge=2.)
        a.ui(.55,width=3180,height=678,amplitude=255.,done='FF9B70',ahead='542821',pin='FFE6CA',ruler=.4,polish=.92)
    return c.image()
if __name__=='__main__':
    c=Canvas(1280);a=Spectrum(c)
    choices=list(map(int,sys.argv[1:])) or [0,1,2,3,4,5]
    pics=[look(c,a,n) for n in choices]
    board(pics,'strata-01.jpg',2,734)
    c.gpu()
    c.release()
    print(guard.report(ROOT))

