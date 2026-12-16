"""Follow the live NES gutter to its official keyboard shortcut."""
from stage import *
from official import codicon
from ink import pointer
from register import key_motion
JUMP=1006
MENU_SCALE=2.295
MENU_AT=(242.,908.46-358.*MENU_SCALE)
def menu_point(x,y):
    return MENU_AT[0]+x*MENU_SCALE,MENU_AT[1]+y*MENU_SCALE

def tooltip(c,active=False):
    xf(c,*MENU_AT,MENU_SCALE)
    rr(c,0.,0.,390.,358.,7.,0x000000,.56,blur=6.)
    rr(c,0.,0.,390.,358.,7.,0x252526)
    rr(c,0.,0.,390.,358.,7.,0x474747,1.,1.5)
    text(c,'Copilot Next Edit Suggestion',32,35,24.,0xA7A7A7,HEADER,ls=-.01)
    rows=[('check','Go To / Accept','Tab'),('close','Reject','Escape'),
          ('collapse-all','Show Collapsed',''),('settings-gear','Settings',''),
          ('comment','Feedback','')]
    for j,(icon,title,key) in enumerate(rows):
        y=93.+48.*j
        if j==0 and active:rr(c,5.,y-23.,380.,46.,5.,0x0C548F)
        codicon(c,icon,47.,y,30.,0xF5F5F5 if j==0 and active else 0xD4D4D4)
        text(c,title,83.,y,26.,0xFFFFFF if j==0 and active else 0xD4D4D4,MENU)
        if key:
            w=64. if j==0 else 96.
            color=0xE2E2E2 if active and j==0 else 0x9B9B9B
            rr(c,369.-w,y-18.,w,36.,3.5,color,1.,1.7)
            text(c,key,369.-.5*w,y,22.,color,MENU,align=.5)
    line(c,0.,310.,390.,310.,1.,0x444444)
    text(c,'Learn More',32,333,22.,0x56A8E3,MENU)
    c.restore()
def tip(st,name,active):
    return st.make(name,TIP_SIZE,st.res,lambda c:tooltip(c,active))

def arrow(st,x,y,z=1.,opacity=1.,cam=None):
    if opacity<.001:return
    def draw(c):pointer(c,25.,20.,1.,-5.)
    icon=st.make('cursor',(112.,135.),3.8,draw)
    st.draw(icon,(112.,135.),(x,y,0.),z=z,anchor=(25./112.,20./135.),opacity=opacity,camera=cam)
def hint_camera(q):
    settle=ramp(q,771.,849.)
    drift=ramp(q,827.,1010.)
    z=1.+.014*settle+.117*drift
    x=960.-18.*settle-42.*drift
    y=540.+11.*settle-63.*drift
    focus=ramp(q,845.,918.)*(1.-ramp(q,970.,1006.))
    return view(x+22.*focus,mix(y,505.,focus),z+.066*focus)

@lru_cache(None)
def registration():
    # Match the ink on the shortcut, independent of the width the physical
    # key needs for its extra arrow. Account for the key's resting slope.
    printed,w,em=shape('Tab',MENU,0.)
    b=printed.computeTightBounds()
    visible=22.*MENU_SCALE
    x=visible*(b.centerX()/em-.5*w)
    y=visible*(b.centerY()/em+.35)
    stamped,_,units=shape('Tab',LABEL,TAB_SPACE)
    g=stamped.computeTightBounds()
    start=(visible*b.width()/em)/(106.*g.width()/units)
    cx=56.-208.+106.*g.centerX()/units
    cy=114.-112.-37.+106.*(g.centerY()/units+.35)
    return start,x-start*cx,y-start*cos(radians(9.))*cy

def hint_key(st,q,cam):
    # The editorial rendering begins exactly on the shortcut printed in VS Code.
    contact=q-JUMP
    if q<922. or contact>28.:return
    into=ease(q,922.,961.,2.15)
    bow=pulse(q,957.,9.)
    out=ease(contact,8.,26.)
    pressure=ramp(contact,-5.7,-.1)*(1.-ramp(contact,1.9,10.))
    x0,y0=menu_point(337.,93.)
    start,dx,dy=registration()
    x=mix(x0+dx,1426.,into)+11.*bow+56.*out
    y=mix(y0+dy,487.,into)-82.*sin(pi*into)-26.*out
    z=mix(start,1.02,into)+.065*bow-.019*pressure-.085*out
    alpha=ramp(q,922.,927.6)*(1.-ramp(contact,9.3,22.))
    st.key(x,y,z,-19.*sin(pi*into)+2.*bow+3.1*out,pressure,alpha,0.,cam)

TIP_SIZE=(1200.,964.)
def hint(st,q):
    shade=ease(q,833.,881.)
    st.open(tuple(mix(31.,n,shade) for n in (8,12,16)))
    cam=hint_camera(q)
    hot=step(q,831.,839.)
    travel=ease(q,784.,834.,1.75)
    scull=ease(q,858.,893.,1.85)
    # Leave room for the entire pointer between the label and shortcut.
    # Crossing the top row produces the audible tick on frame 900.
    select=ease(q,884.75,909.75,1.9)
    # Reach the clear column before the tip crosses into the active row.
    # The vertical entry and the matching tick remain on the same frame.
    column=ease(q,877.25,902.75,1.9)
    tx,ty=menu_point(276.3,87.)
    x=1102.-787.*travel-74.*sin(pi*travel)+115.*scull+(tx-430.)*column
    y=491.+489.*travel-124.*sin(pi*travel)-500.*scull+(ty-480.)*select
    if hot<1.:st.full(st.ui('down',top='12',mode='down'),camera=cam)
    if hot>0.:st.full(st.ui('active',top='12',mode='hover-arrow'),camera=cam,opacity=hot*(1.-.946*shade))
    scale=ramp(q,837.,842.)
    hit=int(y<MENU_AT[1]+116.*MENU_SCALE)
    if scale>0.:
        hover=tip(st,'tooltip'+str(hit),bool(hit))
        st.draw(hover,TIP_SIZE,(0.,14.*(1.-scale),0.),anchor=(0.,0.),camera=cam,opacity=scale)
        if 921.6<q<948.:
            # The embossed label occupies the same spot as the shortcut
            # while the cap rises. Restore the printed legend behind it.
            cover=st.make('inlay',(96.,54.),1.,lambda c:c.clear(0xff0C548F))
            veil=ramp(q,921.6,925.6)*(1.-ramp(q,933.,947.))
            x0,y0=menu_point(337.,93.)
            st.draw(cover,(68.*MENU_SCALE,40.*MENU_SCALE),(x0,y0,0.),camera=cam,opacity=veil)
    arrow(st,x,y,1.08,ramp(q,773.,786.)*(1.-ramp(q,925.,943.)),cam)
    hint_key(st,q,cam)

def stills(keys,name='hint-a'):
    st=Stage(Device())
    for k in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:hint(st,t*60.),k/60.)
        Image.fromarray(p).save(OUT/(f'{name}-{k}.png'))
