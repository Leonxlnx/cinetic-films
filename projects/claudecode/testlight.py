from testwave import *
from clocking import *
def light(c,a,i):
    c.start(0)
    if i==0:
        c.world('151414','2C2523',lamp=(1100,485,930,780),grain=.011,shade=.062)
        a.light(y=544,gap=337,fade=401,width=810,height=425,depth=537.,pitch=23,fan=245,
                yaw=-4.,drift=.086,tint=.52,count=14,offset=.493,blur=.088,soften=.41,edge=1.89,
                mid='B8462D',hot='F87550',lip='FFCEA8',fiber=.21,highlight=1160,spread=433)
        lockup(c)
    elif i==1:
        c.world('EAE7DC','FFFEF8',lamp=(1060,495,1200,820),shade=.012)
        a.light(y=595,gap=339,fade=315,width=873,height=428,depth=480.,pitch=12,fan=122,
                yaw=4.,drift=-.039,tint=.44,count=9,offset=.413,blur=.112,soften=.31,edge=2.3,
                dark='C0462D',mid='DC5833',hot='F67E59',lip='FFE2C1',fiber=.25,highlight=1100,spread=310)
        c.icon('star',712,530,91,CORAL)
        c.type('Claude Code',1024,530,86,INK,weight=490,track=-.042)
    elif i==2:
        c.world('121010','422019',lamp=(460,265,1510,900))
        a.light(x=770,y=755,gap=0.,fade=.1,width=2900,height=400,depth=1140,pitch=24.,roll=-11.,yaw=-28.,
                offset=.61,reach=.3,blur=.13,soften=.24,drift=-.27,tint=.46,count=25,spread=280.,highlight=425.,
                dark='3B1715',mid='A93A28',hot='F87550',lip='FFD6B4',edge=2.38,fiber=.34)
        c.lens((.21,1.,650,17.))
    elif i==3:
        c.world('161414','2C2220')
        a.light(x=X,y=Y,gap=0.,fade=.01,width=1510,height=672,depth=656,pitch=6.,roll=0.,yaw=-7.,
                offset=.41,reach=.53,blur=.088,soften=.39,drift=.08,tint=.48,count=13,wall=1.,aperture=147.,
                decay=.04,edge=2.13,dark='3A1714',mid='AC3828',hot='F96E4A',lip='FFCDA7',fiber=.26)
        c.type('Build in your terminal',X,535,79,weight=475)
    elif i==4:
        c.world('191718','2D2423')
        a.light(x=911,y=540,gap=0.,fade=.01,width=1580,height=535,depth=394,pitch=12.,roll=0.,yaw=20.,
                offset=.468,reach=.53,blur=.047,soften=.24,drift=.016,tint=.48,count=8,edge=1.36,
                dark='281814',mid='763126',hot='EB5F39',lip='FFBB8D',fiber=.83)
        c.use(stage(996,551,2.,18.,11.,0.,2160.,X,Y))
        a.ui(.50,x=X,y=552,width=1380,height=390,stretch=.045,drag=.9,amplitude=169.,ruler=.43,
                done='FF9A72',ahead='422119',pin='FFF4DC',scale='AE684D',polish=.81,flag=10,pen=3)
    elif i==5:
        c.world('F7F5EF',shade=0.,grain=.003)
        c.use(stage(1018,509,2.14,-7.,9.,0.,2570.,959,507))
        a.ui(.48,polish=.44,drag=1.,stretch=.1)
        c.icon('pointer',985,590,60,'000000',.24,soft=3.)
        c.icon('pointer',985,582,59,PAPER)
        c.icon('pointer',985,582,51,'191919')
        c.lens((1.,0.,991.,7.8))
    return c.image()
if __name__=='__main__':
    c=Canvas(1280);a=Spectrum(c)
    board([light(c,a,k) for k in range(6)],'strata-02.jpg',2,712)
    c.gpu()
    c.release()

