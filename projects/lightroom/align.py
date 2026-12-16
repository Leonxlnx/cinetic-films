from look import *
def layout(width=800):
    lens=Device(width);mount=Alpine(lens);headline=Headline(lens)
    for i,(cx,cy,yaw,y,tw,h,z,fg,angle,d,sun) in enumerate([
     (.436,.095,-.32,.081,1.24,.473,1.29,.0,-.157,-1.62,(.70,.57)),
     (.448,.084,.45,.081,1.19,.456,1.34,.0,-.174,-1.54,(.74,.529)),
     (.444,.143,.0,.122,1.18,.474,1.325,.0,-.204,-1.43,(.80,.69)),
     (.443,.192,-.8,.164,1.16,.403,1.322,1.,.112,-.43,(.82,.48)),
     (.398,.177,.0,.139,.95,.384,1.36,.0,-.21,-1.48,(.733,.463)),
     (.434,.107,.0,.102,1.215,.457,1.32,.0,.116,-1.46,(.71,.56))
    ]):
        budget(ROOT)
        def expose(t,mid):
            mount.begin(camera(cx,cy,z,yaw=yaw),now=2.+i*.2,solar=sun,flip=.92 if i==3 else -.92,density=d)
            headline.draw(mount,x=cx-.008 if i!=4 else .318,y=y,z=8.49,w=tw,h=h,angle=angle,pigment=fg,ice=0.,spread=.282,turn=-.016,layers=15,polish=.54)
            headline.draw(mount,'lead',x=(.207 if i!=4 else .202),y=y-h*.58,z=8.56,w=.293,h=.093,pigment=fg)
            mount.summit()
        pic=lens.output(expose,0.)
        Image.fromarray(pic).save(OUT/f'layout{i}.png')
if __name__=='__main__':layout()
