"""Light and torsion tests. One recorded flick releases each physical hinge."""
from register_test import *
import register

def write_test(name):
    txt=variant(name)
    if name not in ('press.vert','press.frag'):return txt
    txt=txt.replace('void main()',source('overtone.glsl')+'\nvoid main()')
    if name=='press.vert':
        txt=txt.replace('float x=tile.x', '''if(ctrl.y>.0){
        float phase=(ctrl.x-arrivalOf(serial))/102.+.25;
        opened=mix(opened,ramp(phase),ctrl.y);
    }
    float x=tile.x''')
        txt=txt.replace('    // Distortion-free', '''    if(ctrl.z>.0){
        float tm=leadingEdge(ctrl.x,serial,y,side);
        float contact=exp(-pow(abs(tm/4.5),2.));
        float after=exp(-pow(abs((tm-9.8)/6.7),2.));
        float lift=ctrl.z*(contact-.32*after);
        float bound=max(.0,width-.74872);
        q.z+=lift*(28.*bound+9.*y);
        q.y-=lift*side*1.9*y*bound;
        // Keep the full out-of-plane arc. Relax only its lateral component
        // where the upper center pair would touch during the earlier turns.
        float relax=side<0. ? .72 : .5;
        q.x-=curl*47.*waveY*relax;
        q.y-=side*curl*46.*waveY*relax;
    }
    // Distortion-free''')
    else:
        txt=txt.replace('    float grain=noise', '''    if(ctrl.z>.0){
        float tm=leadingEdge(ctrl.x,k*12.-.5,y,side);
        float hot=bell(tm*.29);
        float thin=bell(tm*1.18);
        float flare=ctrl.z*(.21*hot+.44*thin);
        ink+=silk*flare*max(.42*score,ridge);
        ink+=silk*hot*.040*(.25+.75*mark.z);
    }
    float grain=noise''')
    return txt

MODES=[(0.,0.),(.42,.52),(.62,.85),(.70,1.3)]

def framing(f):
    def revised(*args,**kwargs):
        rise=pulse(f,351.,37.)*(1.-ramp(f,387.,426.))
        kwargs['x']+=98.*rise
        kwargs['y']-=82.*rise
        kwargs['z']-=.135*rise
        return view(*args,**kwargs)
    return revised

class Waves(Stage):
    def __init__(self,lens):
        with patch.object(press,'source',write_test):super().__init__(lens)
        self.test=self.press
        self.normal=Press(lens)

def playback(st,q,i,style=2):
    if q<PRESS+122.:
        st.press=st.normal
        send(st.test.p,ctrl=(0.,0.,0.))
        run(st,q,style if i else 0)
    else:
        st.press=st.test
        strength,ripple=MODES[i]
        send(st.press.p,ctrl=(q-PRESS,strength,ripple))
        if i==2:
            with patch.object(register,'view',framing(q-PRESS)):press_motion(st,q)
        else:press_motion(st,q)

def panels(keys,styles=(0,1,2),gate=384):
    st=Waves(Device(gate))
    h=gate*9//16
    board=Image.new('RGB',(len(styles)*(gate+5),len(keys)*(h+18)),(12,16,20))
    pen=ImageDraw.Draw(board)
    for row,k in enumerate(keys):
        for col,j in enumerate(styles):
            budget(ROOT)
            pic=st.lens.output(lambda t,tm:playback(st,t*60.,j),(k+PRESS)/60.)
            x=col*(gate+5);y=row*(h+18)
            board.paste(Image.fromarray(pic),(x,y));pen.text((x+1,y+h+1),f'{k}    {j}',(167,186,211))
    board.save(ROOT/'research/crest-a.jpg',quality=97,subsampling=0)
if __name__=='__main__':panels([302,312,326,337,345,359,375],(0,2,3))
