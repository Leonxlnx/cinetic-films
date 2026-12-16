"""Editorial alternatives for the change of scale at the mention.

The alternatives preserve the native mention, exact motion end and final typography.
Keep the surrounding text unchanged to judge the quality of the handoff.
"""
from mention_axis import *
from storyboard import sheet

HEIGHT_AT_JOIN=30.*question_at(CUT).k
INK_AT_JOIN=native_sign(CUT)
COUNTER_SHIFT=centre_offset('message')
OUTSET_X=INK_AT_JOIN.anchor()[0]+COUNTER_SHIFT[0]*HEIGHT_AT_JOIN
OUTSET_Y=INK_AT_JOIN.anchor()[1]+COUNTER_SHIFT[1]*HEIGHT_AT_JOIN
OUT_V=-13.+23.*(big_at(1000.,0.,0.,'message').ink[2])*.001
INSET_AT_JOIN=named_target(CUT)
LABEL_X,LABEL_Y=INSET_AT_JOIN.map(*LABEL_RUN.anchor())
FULL_INNER=INNER.ink[2]-INNER.ink[0]
TEXT_WIDTH=LABEL_RUN.ink[2]-LABEL_RUN.ink[0]
NATIVE_INNER=FULL_INNER/TEXT_WIDTH
MARKET='reader'

def inter_window(u):
    size=curve(u,(406.,11800.),(431.,3410.,-163.),(442.,2240.,-48.),
               (460.,1760.,-14.),(468.,1584.,-38.),(476.,1303.,-28.),(480.,1193.))
    x=curve(u,(410.,923.),(442.,960.),(460.,924.,-4.),(468.,750.,-39.),
               (476.,464.,-15.),(480.,425.))
    return big_at(size,x,540.)

def active_window(u):
    if u>=CUT:return native_sign(u)
    h=curve(u,(406.,17200.),(431.,4760.,-225.),(442.,3018.,-60.),
            (455.,2434.,-26.),(460.,2290.,-30.),(468.,1902.,-61.),
            (474.,1549.,-35.),(477.,1467.,-23.),(480.,1400.))
    x=curve(u,(410.,925.),(442.,960.),(460.,926.,-4.),(467.,763.,-48.),
            (473.,505.,-22.),(477.,OUTSET_X,OUT_V),(481.,OUTSET_X-5.))
    y=540.+COUNTER_SHIFT[1]*h*smooth(u,462.,477.)
    return big_at(h,x,y,'message')

def strike_gap(u):
    gap=TAG_SCALE*(LABEL_RUN.ink[0]-AT_CHAR.ink[2])
    return curve(u,(476.,45.,24.),(477.,69.,21.5),(481.,99.),
                (490.,66.,-2.8),(509.,11.8,-1.),(518.,gap))

def new_named_target(u):
    at=question_at(u)
    home=text_track(u)
    edge=at.box(AT_CHAR.ink)[2]
    first=edge+strike_gap(u)
    h=curve(u,(475.,87.),(483.,91.),(511.,TAG_SIZE))
    cy=interp(540.,home.map(*LABEL_RUN.anchor())[1],smooth(u,482.,512.))
    return Motion.pinned(first,cy,h/30.,LABEL_RUN.ink[0],LABEL_RUN.anchor()[1])

def early_label(u,native):
    # Give the name and sign distinct times to turn around. The empty gap grows
    # until four frames after the counter has become a real Slack character.
    x=curve(u,(405.,960.),(445.,960.),(458.,927.),(466.,940.,10.),
            (472.,1112.,39.),(476.,1245.,15.),(477.,LABEL_X,9.65),
            (481.,LABEL_X+16.))
    level=smooth(u,437.,449.)
    if native:
        final=INSET_AT_JOIN.k
        width=curve(u,(405.,NATIVE_INNER),(461.,NATIVE_INNER),
                      (477.,final,.025),(481.,final+.056))
        return Motion.pinned(x,540.,width,*LABEL_RUN.anchor(),level)
    width=curve(u,(405.,1.),(461.,1.),(477.,1.16,.009),(481.,1.18))
    return Motion(x,540.,width,level)

def locked_center(u):
    return curve(u,(410.,923.),(442.,960.),(452.,944.,-3.6),
            (460.,926.,-2.1),(463.,908.,-15.),(470.,651.,-53.),
            (474.,483.,-18.),(477.,OUTSET_X,OUT_V),(481.,OUTSET_X-5.))

def joined_window(u):
    if u>=CUT:return native_sign(u)
    h=curve(u,(406.,17200.),(431.,4760.,-225.),(442.,3018.,-60.),
            (454.,2580.,-24.),(460.,2420.,-30.),(466.,2110.,-72.),
            (470.,1830.,-63.),(474.,1549.,-35.),(477.,1467.,-23.),(480.,1400.))
    y=540.+COUNTER_SHIFT[1]*h*smooth(u,462.,477.)
    return big_at(h,locked_center(u),y,'message')

def joined_label(u):
    if u>=CUT:return new_named_target(u)
    x=locked_center(u) if u<460. else curve(u,
            (460.,926.,-2.1),(466.,940.,10.),(472.,1112.,39.),
            (476.,1245.,15.),(477.,LABEL_X,9.65),(481.,LABEL_X+16.))
    width=curve(u,(405.,80.5/30.),(461.,80.5/30.),
                  (477.,INSET_AT_JOIN.k,.025),(481.,INSET_AT_JOIN.k+.056))
    return Motion.pinned(x,540.,width,*LABEL_RUN.anchor(),smooth(u,434.,445.))

def composite(pg,t,which=0):
    pg.clear(BLACK)
    if which==0:
        invoke(pg,t)
        return
    if t>=518.:
        invoke(pg,t)
        return
    if t>=CUT:
        ambient_rows(pg,t)
        if t>=503.:
            # The final comparison after the turn uses the exact native highlight.
            def background(g):
                l,u,r,d=MENTION_RUN.ink
                coverage=finish(t,503.,523.,2.55)
                g.area(l-4.5,-26.2,(r-l+9.)*coverage,36.5,HIGHLIGHT,
                      smooth(t,503.,513.),rad=5.1)
            l,u,r,d=MENTION_RUN.ink
            travel(pg,t,text_track,background,(l-5.,-27.,r+5.,11.),.27)
        color=blend(WHITE,ICE,smooth(t,493.,518.))
        motion_letter(pg,t,native_sign,color,.29,43.)
        moving_words(pg,t,LABEL_RUN,color,new_named_target,.27)
        return
    native=which in (2,4,5) or which==3 and t>=469.
    contour=joined_window if which in (4,5) else active_window if native else inter_window
    main=LABEL_RUN if native else INNER
    def where(u):
        return joined_label(u) if which in (4,5) else early_label(u,native)
    def draw(page,reverse):
        if not reverse:
            if which!=5:ambient_rows(page,t)
            else:
                for i,entry in enumerate(HISTORY):
                    def locate(u):
                        a=ring_entries(u,i)
                        out=.44*smooth(u,430.,449.)
                        fade=a.opacity*(1.-smooth(u,472.,522.))*(1.-out)
                        return replace(a,opacity=fade)
                    compact_live(page,t,entry,locate,.34,
                        focus=interp(focus_value(404.,i),1.,smooth(t,405.,442.)))
        elif t<477.:
            for i,entry in enumerate(HISTORY):
                def locate(u):
                    a=ring_entries(u,i)
                    fade=.93*smooth(u,419.,442.)*(1.-smooth(u,468.,477.))
                    return replace(a,opacity=fade)
                compact_live(page,t,entry,locate,.34,invert=True)
        if t>434.:moving_words(page,t,main,INK if reverse else WHITE,where,.24)
    draw(pg,False)
    surface=Page(pg.width,pg.height,pg.rate,back=blend(0xf2f3f5,WHITE,smooth(t,465.,477.)))
    draw(surface,True)
    mask=coverage_mask(pg,t,contour,.29,54.,.82)
    cover(pg,surface,mask)

def parameters():
    print('Lato contact',HEIGHT_AT_JOIN,OUTSET_X,OUTSET_Y,OUT_V)
    print('Name contact',LABEL_X,LABEL_Y,'target scale',INSET_AT_JOIN.k)
    for name,position,variant in [
            ('A',type_window,None),('B',inter_window,False),('C',active_window,True)]:
        print(name)
        for t in (449.,460.,464.,469.,472.,476.,477.,479.,481.,487.,498.,510.,518.):
            run=INNER
            if t<CUT:
                at=position(t).ink
                p=inner_name(t) if variant is None else early_label(t,variant)
                if variant:run=LABEL_RUN
            else:
                at=native_sign(t).ink
                p=named_target(t) if variant is None else new_named_target(t)
                run=LABEL_RUN
            bounds=p.box(run.ink)
            print('%4d'%t,'at',np.round(at).astype('int32'),'name',np.round(bounds).astype('int32'),
                  'gap',round(bounds[0]-at[2],1))

def shapes():
    # Keep one of each opening form and compare the registration before and after the cut.
    times=(448.,462.,469.,476.,477.)
    codes=[chr(65+i)+'  %.2f'%(t/60.) for i in range(3) for t in times]
    def pose(pg,i):composite(pg,times[i%len(times)],i//len(times))
    sheet('proof/mention-options.jpg',pose,codes,len(times),352)

def phase():
    times=(423.,438.,453.,465.,471.,483.,497.,507.)
    codes=[chr(66+i)+'  %.2f'%(t/60.) for i in range(2) for t in times]
    def pose(pg,i):composite(pg,times[i%len(times)],1+i//len(times))
    sheet('proof/mention-phase.jpg',pose,codes,4,392)

def optical():
    times=(436.,448.,455.,463.)
    choices=(2,4,5)
    codes=[chr(65+i)+'  %.2f'%(t/60.) for i in choices for t in times]
    def pose(pg,i):composite(pg,times[i%len(times)],choices[i//len(times)])
    sheet('proof/mention-registration.jpg',pose,codes,len(times),379)

def macro():
    timestamps=(456.,462.,467.,471.,475.,479.)
    w,h=636,272
    board=Page(2*(w+6),3*(h+6),back=0x323234)
    for i,t in enumerate(timestamps):
        page=Page(back=BLACK)
        composite(page,t,4)
        pos=joined_label(t)
        cx=int(pos.map(*LABEL_RUN.anchor())[0])
        crop=page.ready()[540-h//2:540+h//2,cx-w//2:cx+w//2]
        x,y=(i%2)*(w+6),(i//2)*(h+6)
        board.paste(np.ascontiguousarray(crop),x,y)
    keep('proof/mention-detail.png',board)

def contact():
    a=joined_window(476.9999)
    b=joined_window(477.)
    x=joined_label(476.9999)
    y=joined_label(477.)
    print('native join symbol',np.round(np.subtract(a.ink,b.ink),4),
          'name',np.round(np.subtract(x.box(LABEL_RUN.ink),y.box(LABEL_RUN.ink)),4))
    for t in (449.,460.,462.,464.,467.,469.,471.,473.,475.,476.,477.,479.,481.,487.,498.,510.,518.):
        outer=joined_window(t)
        label=joined_label(t)
        ink=label.box(LABEL_RUN.ink)
        fraction=inside_stats(outer,LABEL_RUN,label)
        edge=ink[0]-outer.ink[2]
        m1=joined_label(t-.5).map(*LABEL_RUN.anchor())[0]
        m2=joined_label(t+.5).map(*LABEL_RUN.anchor())[0]
        print('%4d'%t,'shape right %6.1f'%outer.ink[2],'name left %6.1f'%ink[0],
              'gap %6.1f'%edge,'inverted %3.1f'%(fraction*100.),'speed %4.1f'%(m2-m1))

if __name__=='__main__':
    guard.budget(P,10)
    for arg in sys.argv[1:]:globals()[arg]()
