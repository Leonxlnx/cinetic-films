"""Assemble the private launch conversation using a moving perspective camera."""
from .filament import *

def slab(pg,t,location,msg,part='full',alpha=1.,**opts):
    if alpha<.003:return None
    return draw_sheet(pg,t,location,msg,alpha,part,**opts)

def atmosphere(pg,t):
    base=smooth(t,678.,725.)*(1.-smooth(t,763.,831.))
    if base<=.003:return
    low=Page(rate=.164,back=0)
    glow_point(low,1260.-(t-729.)*4.6,520.,1320.,0x21B396,base*.35,1.27,1.)
    glow_point(low,580.+(t-729.)*4.,274.,920.,0x3B9CFF,base*.23,1.11,1.)
    glow_point(low,911.,590.,893.,0x48D5E4,base**2*.12,1.,.6)
    screen(pg,low.ready())

def background_plate(pg,t):
    atmosphere(pg,t)
    packets=background(t)
    traces=collect(t)
    wires=traces.items
    for active in sorted(packets+wires,key=lambda q:q.z,reverse=True):
        if isinstance(active,Segment):active.draw(pg)
        else:raster(pg,active)
    irradiate(pg,wires)
    draw_rays(pg,t,traces.rays)
    if 729.<t<744.:
        x,y,z=camera(t).pixels(trunk()[-1])
        a=smooth(t,729.,733.)*(1.-smooth(t,733.,744.))
        flare(pg,x,y,.63*a,.86)
    for hit,place,offset in [(765.,ELI(t),(68.,0.)),(788.,MAYA(t),(68.,0.)),
                             (900.,GOAL,(22.,42.))]:
        level=smooth(t,hit-8.,hit)*(1.-smooth(t,hit+2.,hit+26.))
        if level>.001:
            x,y,z=camera(t).pixels(place.world(*offset))
            if hit==900.:flare(pg,x,y,level,1.47)
            else:flare(pg,x,y,.81*level,.96)

def shade(pg,t,place,msg,level=.72):
    if level<.005:return
    q=layout(msg)
    transform=camera(t).lens(place)
    pts=projected(transform,corners(q.width,q.height))
    if np.min(pts[:,2])>180.:
        soft_pad(pg,pts,level,blur=65.,expansion=21.)

def question(pg,t):
    if t>=743.:return
    alpha=1.-smooth(t,706.,737.)
    if t>684.:shade(pg,t,ORIGIN,QUESTION,.68*alpha)
    slab(pg,t,ORIGIN,QUESTION,alpha=alpha,sharp=.28,shutter=.24,contact=(610.,121.))

def halo(pg,t,pose,power=1.,hue=CYAN):
    if power<.003:return
    k=camera(t).lens(pose)
    with pg.group():
        pg.canvas.concat(to_skia(k))
        for inset,alpha,width,sigma in [(7.,.38,6.,15.),(4.,.70,2.1,2.8),(2.,.96,2.35,.2)]:
            p=inkpaint(hue,alpha*power,width)
            if sigma>.4:p.setMaskFilter(diffused(sigma))
            pg.canvas.drawRoundRect(rectangle(-inset,-inset,136.+inset*2.,136.+inset*2.),
                                    26.+inset,26.+inset,p)

def source_accent(pg,t,piece):
    h=camera(t).lens(piece.piece(t))
    level=piece.sweep(t)
    if level<=.005:return
    x,y,r,d=piece.run.ink
    q=finish(t,piece.mark-3.,piece.mark+14.,2.4)
    if q<=.001:return
    with pg.group():
        pg.canvas.concat(to_skia(h))
        pg.area(x-11.,BASE-62.,(r-x+22.)*q,86.,0x287DA8,.51*level,rad=7.)

def selected(pg,t,piece):
    if t<=710. or t>=886.:return
    row_power=piece.present(t)*piece.hold(t)
    word_power=piece.present(t)
    if t<piece.mark-9.:
        shade(pg,t,piece.anchor(t),piece.msg,row_power*.80)
        slab(pg,t,piece.anchor,piece.msg,alpha=row_power,sharp=.43,shutter=.29)
        return
    if row_power>.003:
        shade(pg,t,piece.label(t),piece.msg,row_power*.78)
        slab(pg,t,piece.label,piece.msg,'person',row_power,sharp=.21,shutter=.29)
        # Leave contextual copy on its own plane as the quoted part comes forward.
        tail=(1.-smooth(t,piece.move-15.,piece.move+2.))
        tail*=1.-.44*smooth(t,piece.mark,piece.mark+12.)
        slab(pg,t,piece.anchor,piece.msg,piece.suffix,tail,sharp=.29,shutter=.30)
        pulse=smooth(t,piece.mark-9.,piece.mark)*(1.-smooth(t,piece.mark+4.,piece.mark+26.))
        halo(pg,t,piece.label(t),pulse*.82)
    if t>piece.move:
        loc=piece.piece(t)
        x,y,r,d=piece.run.ink
        pts=projected(camera(t).lens(loc),corners(r-x,d-y,x,y))
        soft_pad(pg,pts,.49*(1.-piece.hold(t)),blur=37.,expansion=12.)
    source_accent(pg,t,piece)
    slab(pg,t,piece.piece,piece.msg,piece.part,word_power,sharp=.17,shutter=.20,max_blur=1.1)

def answer_face(t):
    # The profile is registered at the single point where the two paths rejoin.
    depth=1.-soft(t,854.,900.)
    return Plane(GOAL.origin+depth*A([-112.,24.,554.]),GOAL.basis)

def response(pg,t):
    if t<853.:return
    if t>=935.:
        slab(pg,t,GOAL,ANSWER,alpha=1.-smooth(t,985.,1000.),
             sharp=.39,shutter=.29,contact=(488.,88.))
        return
    # The shoulder and native APP label arrive behind the two surviving fragments.
    strength=smooth(t,866.,900.)
    if strength>.003:
        pose=answer_face(t)
        shade(pg,t,pose,ANSWER,strength*.76)
        slab(pg,t,answer_face,ANSWER,'author',strength,sharp=.11,shutter=.28)
    slab(pg,t,answer_face,ANSWER,'avatar',smooth(t,855.,889.),sharp=.13,shutter=.26)
    pulse=smooth(t,885.,900.)*(1.-smooth(t,903.,935.))
    halo(pg,t,GOAL,pulse,TEAL)
    if t<886.:
        for partname in ('at','.'):
            slab(pg,t,GOAL,ANSWER,partname,smooth(t,866.,885.),sharp=.13,shutter=.21)
    else:
        slab(pg,t,GOAL,ANSWER,'body',1.,sharp=.10,shutter=.23)

def draw(pg,t):
    pg.clear(BACK)
    if t<=START:boundary(pg,False);return
    if t<951.:background_plate(pg,t)
    if t<743.:question(pg,t)
    if t>853. and t<1000.:response(pg,t)
    if 710.<t<886.:
        for piece in reversed(PICKS):selected(pg,t,piece)
    if t>=966.:
        from .transfer import enter_reply
        enter_reply(pg,t)
