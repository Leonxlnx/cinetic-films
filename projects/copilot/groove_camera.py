"""Three variations of the first reveal, scored from one leaf of a six-fold print."""
from geometry import point,project
from overture import *
from unittest.mock import patch

def inject(name):
    txt=source(name)
    if name not in {'press.frag','press.vert'}:return txt
    txt=txt.replace('#version 430','#version 430\nuniform int study;')
    if name=='press.vert':
        txt=txt.replace('release*55.*(k-.5)','release*55.*(mix((floor(serial*.5)+.5)/6.,k,cut)-.5)')
        return txt.replace('    // Distortion-free',source('groove_bend.glsl')+'\n    // Distortion-free')
    txt=txt.replace('void main()',source('groove_light.glsl')+'\nvoid main()')
    a=txt.index('        vec2 glyph')
    b=txt.index('    }else if(kind==5)',a)
    mark='''        if(study>0){
            ink=leading(ink,silk,y,mark.z,os,norm.z);
            if(score>.95)ink=microgeometry(ink,silk,x,y,os,norm.z);
        }else{
'''+txt[a:b]+'''        }
'''
    return txt[:a]+mark+txt[b:]

class Pilot(Stage):
    def __init__(self,lens):
        with patch('press.source',inject):super().__init__(lens)
def angle(q,style):
    into=step(q,-6.,46.)
    arrive=ease(q,14.,53.,1.93)
    leave=1.-arrive
    glide=pulse(q,14.,13.)
    pulse1=pulse(q,2.,2.8)
    stock=camera(q)
    if style==0:return stock
    f=1170.+148.*into
    target=point(2,plane=f)
    if style in (1,4):
        yaw=-22.+9.*into
        pitch=-9.-11.*into
        roll=-19.+6.*into
        offset=(4.5-16*into,-2.4+5.8*into)
        z=22.94-4.9*into+1.6*glide
    if style==2:
        yaw=15.+12.*into
        pitch=-32.-13.*into
        roll=-8-13*into
        offset=(3.8-12*into,.8+4.3*into)
        z=24.2-6.1*into
    if style==3:
        yaw=-8.+5.*into
        pitch=-15.-8.*into
        roll=-25.+26*into
        offset=(13.-28*into,5.9-10*into)
        z=19.2+5.8*glide
    if style==5:
        yaw=-11.+12.*into
        pitch=6.-29.*into
        roll=-23.+11.*into
        offset=(6.-19.*into,-3.+9.*into)
        z=26.2-6.1*into+.45*glide
    if style==6:
        yaw=-24.+19.*into
        pitch=-12.-5.*into
        roll=-12.+6.*into
        offset=(6.-15.*into,-3.+9.*into)
        z=30.3-9.2*into
    # Match the shot's angular trajectory exactly after the stamp has passed.
    tug=ramp(q,-18.,49.)
    turn=ease(q,23.,112.,1.83)
    catch=pulse(q,78.,18.)
    yaw=mix(yaw,-12.*(1.-turn)+39.*catch,arrive)
    pitch=mix(pitch,(-21.+tug*9.)*(1.-turn)+27.*catch,arrive)
    roll=mix(roll,(-2.-12.*tug)*(1.-turn)-19.*catch,arrive)
    return view(mix(target[0]+offset[0],stock['aim'][0],arrive),
                mix(target[1]+offset[1],stock['aim'][1],arrive),
                zoom(z*(1.-.025*pulse1),stock['extent'][1],arrive),
                yaw,pitch,roll,mix(f,stock['extent'][0],arrive),depth=target[2]*leave)
def imprint(st,q,style):
    st.open()
    rotate=ramp(q,31.,86.)*(1.-ramp(q,86.,122.))
    press=ease(q,129.,182.,2.01)
    settle=pulse(q,180.,12.)
    clear=ease(q,226.,283.,2.08)
    advance=step(q,0.,139.)
    gap=168.*press+8.*settle+632.*clear
    if q>=136. and q<249.:title(st,q)
    st.press.draw(q/60.,angle(q,style),split=(0.,0.),spread=(0.,0.),light=.29+.18*step(q,0.,38.)+.52*ease(q,33.,112.)-.81*ease(q,117.,210.),
                  slit=gap,curl=.64*rotate,wind=advance*.7,release=clear*2.,
                  amount=1.,stamp=1.,study=style)
def boards(times,styles=(0,1,2,3),width=640,prefix='stamp'):
    st=Pilot(Device(width))
    for k in times:
        for i in styles:
            budget(ROOT)
            y=st.lens.output(lambda t,tm:imprint(st,t*60.,i),k/60.)
            Image.fromarray(y).save(OUT/f'{prefix}-{i}-{k}.png')

if __name__=='__main__':boards([0,14,24,34],styles=(1,2,3))
