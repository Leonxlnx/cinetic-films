"""The chosen number bisects each green fold. The iris folds still number six."""
from entry import *
from rhetoric import typecase,IVORY,ACID,LILAC
BEGIN=439
NEXT=771
UP=TOP
CUE=(316.,984.)

def code_edge(st,q):
    # The slit starts on the actual editor caret. Code only reappears when
    # the two halves of the chevron have become the gutter suggestion.
    cam=page_lens(q)
    x,w=caret(TOP,'12')
    cx=960.+(x+w-cam['aim'][0])*cam['extent'][1]
    pressure=ease(q,441.,469.,1.98)
    height=step(q,437.,469.)
    border=(cx,1240.*pressure,.19*sin(pi*pressure),1.2*height)
    tex=st.ui('e-new',top='12',mode='new',hot=TOP,blink=1.)
    st.full(tex,camera=cam,slit=border)

def half_type(st,q):
    # One sentence, two independent hinge axes. The color changes only
    # where the thought refers to the untouched bottom half.
    tx=typecase(st)
    progress=step(q,557.,704.)
    scale=1.+.037*progress
    x=476.-15.*progress
    words=[('And the',IVORY),('other',IVORY),('half?',LILAC)]
    for j,(s,ink) in enumerate(words):
        b=569.+j*7.
        open_=(q-b)/26.
        close=(714.-8.*j-q)/24.
        aperture=min(open_,close)
        if aperture<=0.:continue
        w=width(s,194.,TITLE,-.012)
        if j==0:w-=5.
        dx=x-335.+w*.5
        travel=sin(pi*clip(aperture))
        tx.word(s,dx,329.+193.*j,194.,aperture,ink,space=-.012,delay=.26,
           roll=1. if j<2 else -1.,wave=.79*travel+.28,
           sweep=-.34+progress*1.93,tilt=(0.,20.*travel,-1.7*travel),
           camera=view(z=scale,x=975.,y=535.))

# Inverse pinhole projection of the two arms and stem onto the arrow-down Codicon.
def project_arrow(unit=132.*.93/16.,scale=1.087):
    cx,cy=CUE
    return (960.+(cx+.5*unit-960.)/scale,
            540.+(cy+3.*unit-540.)/scale,2.5*unit/scale)

def movie(st,q):
    survey=ease(q,455.,556.,2.15)
    angle=1.-survey
    show=ease(q,548.,614.,2.17)
    gather=ease(q,681.,725.,1.92)
    land=ease(q,720.,756.,2.02)
    fit=1.-ease(q,688.,725.,1.87)
    st.open()
    if q>735.:
        im=st.ui('landing',top='12',mode='landing',blink=1.)
        st.full(im,opacity=ease(q,735.,758.))
    if q>756.:
        im=st.ui('down',top='12',mode='down',blink=1.)
        st.full(im,opacity=ramp(q,756.,763.))
    if q<715.:half_type(st,q)
    jump=step(q,462.,569.)
    aim=view(960.+206.*angle,540.-97.*angle,1.087+1.63*angle-.498*show*fit,
             yaw=-23.*angle-14.*show*fit,
             pitch=22.*angle-12.*show*fit,
             roll=-11.*angle-17.*show*fit,
             d=2400.-847.*angle,u=.5+.225*show*fit,v=.5)
    split=min(2.6,max(0.,(q-480.)/22.))
    r=ease(q,688.,734.,1.45)
    glow=.017+.28*jump+.75*ease(q,466.,516.)-.61*ease(q,575.,677.)
    x,y,radius=project_arrow()
    position=(mix(1095.,x,land),mix(527.,y,land))
    radius=zoom(183.,radius,land)
    opp=(1.-ramp(q,760.,768.))
    if opp>.0:
        st.press.draw(q/60.,aim,split=(split,0.),splitDelay=.1274,
            spread=(.0,.0),light=glow,slit=8.5*angle+29.*show*fit,curl=.18*angle+.18*show*fit,
            wind=jump,stamp=1.,converge=(1.2*r,radius,pi*.5*ease(q,698.,739.),opp),at=position)
    if q<469.:code_edge(st,q)

def stills(keys,name='divide-a'):
    st=Stage(Device())
    for k in keys:
        budget(ROOT)
        p=st.lens.output(lambda t,tm:movie(st,t*60.),k/60.)
        Image.fromarray(p).save(OUT/(f'{name}-{k}.png'))
