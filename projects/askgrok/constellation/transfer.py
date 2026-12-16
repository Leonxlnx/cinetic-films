"""Follow the illuminated reply connector to the actual compact Slack reply control."""
from .reply import *
from .filament import *

REPLY_DEPART=972.
REPLY_HIT=1039.

@lru_cache(maxsize=1)
def connector():
    a=GOAL.world(68.,138.)
    b=camera(989.).world(713.,669.,880.)
    c=camera(1002.).world(1056.,556.,586.)
    d=camera(1015.).world(707.,583.,798.)
    e=REPLY_PLANE.world(REPLY_X,CARET_Y[0])
    # The tangent on each side of a control point is shared between consecutive
    # cubic pieces. All points live in the scene, including the final caret.
    ab=cubic(a,a+A([0.,208.,0.]),b-A([123.,173.,23.])*55./63.,b,56)
    bc=cubic(b,b+A([123.,173.,23.]),c-A([-86.,155.,39.]),c,64)
    cd=cubic(c,c+A([-86.,155.,39.])*62./63.,d-A([-154.,111.,146.])*62./80.,d,63)
    de=cubic(d,d+A([-154.,111.,146.])*98./80.,e-A([0.,231.,0.]),e,99)
    return connect(ab,bc,cd,de)

@lru_cache(maxsize=2)
def control():
    return Print((213.,402.,1707.,803.),lambda g:interface(g,caret=0.),1.41)

def enter_reply(pg,t):
    if t>=1054.:
        flat(pg,caret=drive(t))
        return
    strength=smooth(t,971.,977.)*(1.-smooth(t,1032.,1051.))
    atmosphere=smooth(t,976.,997.)*(1.-smooth(t,1016.,1046.))
    if atmosphere>.001:
        q=(t-REPLY_DEPART)/(REPLY_HIT-REPLY_DEPART)
        path=connector()
        spot=interpolate_path(path,np.array([q]))[0]
        x,y,z=camera(t).pixels(spot)
        low=Page(rate=.164,back=0)
        glow_point(low,x-430.,y-145.,1220.,0x318CD1,.32*atmosphere,1.19,1.22)
        glow_point(low,x+229.,y-171.,1232.,0x2CD2AC,.28*atmosphere,1.1,1.12)
        screen(pg,low.ready())
    cables=Tracks(t)
    cables.flow(connector(),REPLY_DEPART,REPLY_HIT,strength,6.45)
    for segment in cables.items:segment.draw(pg)
    irradiate(pg,cables.items)
    draw_rays(pg,t,cables.rays)
    if 1031.<t<1053.:
        x,y,z=camera(t).pixels(connector()[-1])
        strength=smooth(t,1031.,1039.)*(1.-smooth(t,1039.,1053.))
        flare(pg,x,y,strength*.76,.81)
    if t<995.:return
    plate=inspect(t,REPLY_PLANE,control(),smooth(t,995.,1020.),sharp=.37,
                    shutter=.29,contact=(300.,565.))
    raster(pg,plate)
    level=drive(t)
    if level>.001:
        with pg.group():
            pg.canvas.concat(to_skia(camera(t).lens(REPLY_PLANE)))
            pg.rule(REPLY_X,CARET_Y[0],REPLY_X,CARET_Y[1],0xF4F7FA,4.2,level,square=True)
