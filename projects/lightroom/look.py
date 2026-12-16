from mountain import *
from headline import Headline
def study(width=832):
    lens=Device(width)
    mount=Alpine(lens)
    headline=Headline(lens)
    options=[
    (.0,.0,-1.34,-1.,-.12,.092,.02),
    (1.,.0,-.96,-1.,-.08,.065,.01),
    (0.,.0,-1.14,1.,.08,.24,-.03),
    (.1,.83,-1.8,-1.,.16,.38,.04),
    (.0,.15,-2.16,-1.,-.2,.32,-.06),
    (.92,.04,-1.03,-.05,-.3,.17,-.09),
    ]
    for i,(fg,ice,d,a,tilt,span,turn) in enumerate(options):
        budget(ROOT)
        def expose(t,mid):
            mount.begin(camera(.432,.223,1.26,yaw=.4),now=i,solar=(.664,.342),flip=a,density=d)
            headline.draw(mount,x=.413,y=.192,angle=tilt,pigment=fg,ice=ice,spread=span,turn=turn)
            headline.draw(mount,'lead',x=.198,y=-.035,z=8.615,w=.281,h=.095,pigment=fg)
            mount.summit()
        pic=lens.output(expose,0.)
        Image.fromarray(pic).save(OUT/f'type{i}.png')
if __name__=='__main__':study()
