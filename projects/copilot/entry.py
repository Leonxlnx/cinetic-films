"""A VS Code workbench crop, focused on the first real editable argument."""
from stage import *
from official import codicon
LEFT=122.
TOPBAR=193.
SMALL=.646
INSET=TOPBAR+(TOP-2.5)*SMALL*ROW
PICK=375
DIGIT1=397
DIGIT2=408
EXIT=454

def shell(c):
    # The sidebar is closed. Top level shows the tab and the file breadcrumb.
    c.clear(0xff181818)
    c.save()
    c.clipRect(rect(LEFT,TOPBAR,1920.-LEFT,1080.-TOPBAR))
    c.translate(LEFT,INSET-540.*SMALL)
    c.scale(SMALL,SMALL)
    compose(c,row=TOP,hot=TOP,blink=1.)
    c.restore()
    muted=0x9D9D9D
    for j,key in enumerate(('files','search','source-control','debug-alt','extensions')):
        codicon(c,key,61.,64.+125.*j,62.,muted)
    codicon(c,'account',61.,891.,62.,muted)
    codicon(c,'settings-gear',61.,1017.,62.,muted)
    line(c,LEFT,0,LEFT,1080,2.,0x303030)
    rr(c,LEFT+1,0,432.,103.,0,PANEL)
    rr(c,LEFT+1,0,432.,4.,0,0x0078D4)
    rr(c,LEFT+1,103,1798.,90.,0,PANEL)
    codicon(c,'python',LEFT+58,55.,52.,0x519ABA)
    text(c,'pleat.py',LEFT+106,51.,45.,0xF6F6F6,LABEL)
    codicon(c,'close',LEFT+384,55.,43.)
    codicon(c,'play',1588.,55.,43.)
    codicon(c,'chevron-down',1643.,55.,39.)
    codicon(c,'split-horizontal',1757.,55.,44.)
    codicon(c,'ellipsis',1851.,55.,47.)
    codicon(c,'python',LEFT+52.,151.,46.,0x519ABA)
    end=text(c,'pleat.py',LEFT+96.,148.,42.,0xB0B0B0,LABEL)
    codicon(c,'chevron-right',end+37.,151.,43.,0x909090)
    codicon(c,'symbol-namespace',end+91.,151.,42.,0x9CDCFE)
    text(c,'top',end+127.,148.,42.,0xC6C6C6,LABEL)
    line(c,LEFT,TOPBAR,1920,TOPBAR,2.4,0x131313)

def page_lens(q):
    z,center=SMALL,INSET
    Z=(960.-LEFT)/z
    Y=540.-(center-540.)/z
    p=ease(q,296.,373.,2.22)
    focus=ease(q,238.,280.,1.98)
    strike=pulse(q,249.,14.)
    motion=pulse(q,335.,12.)
    v=zoom(1.055,z,focus)
    x=mix(916.,Z,focus)
    y=mix(540.,Y,focus)
    # Match the original tight shot exactly once the edit is in focus.
    x=mix(x,917.,p)
    y=mix(y,548.,p)
    x+=5.8*ramp(q,250.,304.)-3.5*ramp(q,332.,397.)
    y-=3.*ramp(q,285.,324.)
    roll=1.28*motion-1.6*strike
    pitch=6.9*pulse(q,329.,17.)-4.1*strike
    yaw=-4.*pulse(q,324.,16.)+2.5*strike
    v=zoom(v,1.121,p)
    return view(x,y,v,yaw,pitch,roll)

def cockpit(st,c,q):
    # Exactly the same letter positions in both crops.
    wide=st.make('shell',(1920,1080),st.res,shell)
    st.draw(wide,(1920./SMALL,1080./SMALL),(-LEFT/SMALL,540.-INSET/SMALL,0.),anchor=(0.,0.),camera=c)

def first_edit(st,q):
    st.open((31,31,31))
    c=page_lens(q)
    if q<364.:cockpit(st,c,q)
    if q<351.:return
    state='before' if round(q)<PICK else 'select' if round(q)<DIGIT1 else 'first' if round(q)<DIGIT2 else 'new'
    key='e-'+state
    digit='6' if round(q)<DIGIT1 else '1' if round(q)<DIGIT2 else '12'
    im=st.ui(key,top=digit,mode=state,hot=TOP,blink=1.)
    st.full(im,camera=c,opacity=ramp(q,351.,363.))

def stills(keys,name='first-a'):
    from overture import intro
    st=Stage(Device())
    for k in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:(intro if t*60.<280. else first_edit)(st,t*60.),k/60.)
        Image.fromarray(p).save(OUT/(f'{name}-{k}.png'))
