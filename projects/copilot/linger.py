"""Lift the outer edge of the inked reverse with the recoil of its closing fold."""
from endfold import *
import signet
from unittest.mock import patch

TOP='''
        if(seamStyle>=3){
            float f=time*60.;
            float t=tensionWave(verso.x,side,f);
            float cap=smoothstep(.43,.98,abs(2.*verso.y-1.));
            float arc=cap*t*smoothstep(.64,1.,progress);
            float strength=seamStyle==3 ? .83 : 1.16;
            // Keep the entire name on its undisturbed center backing.
            q.z+=189.*arc*strength;
            q.y-=side*12.8*arc*arc*strength;
            q.x+=side*15.*arc*strength;
        }
'''
BASE='''
        if(seamStyle>=3){
            float f=time*60.;
            float hi=max(back.r,max(back.g,back.b));
            float lo=min(back.r,min(back.g,back.b));
            float inkArea=smoothstep(.08,.38,hi-lo);
            float angle=tensionWave(verso.x,side,f);
            float catching=toneWave(verso.x,side,f);
            vec3 tint=side<0.?vec3(.69,.66,1.):vec3(.81,1.,.51);
            float cap=smoothstep(.44,.94,abs(2.*verso.y-1.));
            float key=clamp(dot(faced,normalize(vec3(-.41,-.63,.66))),-.1,.95);
            float shift=seamStyle==3 ? .75 : 1.;
            float flutter=.956+.069*key+.066*catching;
            vec3 gilt=matte*flutter+tint*(.162*catching+.034*angle);
            matte=mix(matte,gilt,shift*cap*inkArea*smoothstep(2275.,2353.,f));
        }
'''
def source_at(name):
    txt=insert(name)
    if name not in ('press.vert','press.frag'):return txt
    txt=txt.replace('void main()',source('hold.glsl')+'\nvoid main()')
    hook='        where=q;\n        verso.zw' if name=='press.vert' else '        if(kind>0&&kind!=5)'
    piece=TOP if name=='press.vert' else BASE
    assert txt.count(hook)==1
    return txt.replace(hook,piece+hook)
class Return(Stage):
    def __init__(self,lens):
        with patch.object(press,'source',source_at):super().__init__(lens)
def recenter(q,style):
    def changed(*args,**kwargs):
        fall=ease(q,2254.,2356.,1.95)*(1.-ease(q,2355.,2495.,1.73))
        wake=pulse(q,2478.,37.)*(1.-ramp(q,2509.,2585.))
        lift=pulse(q,2477.4,8.6)
        tilt=fall*mix(1.,-.12,step(q,2271.,2463.))
        power=.73 if style==3 else 1.
        kwargs['z']+=power*(.093*fall-.0045*lift+.0075*wake)
        kwargs['yaw']+=power*3.1*tilt
        kwargs['roll']-=power*.82*tilt
        kwargs['pitch']-=power*1.6*tilt
        kwargs['x']+=power*(13.*fall+1.81*wake)
        kwargs['y']-=power*(6.5*fall+.88*wake)
        return view(*args,**kwargs)
    return changed
def show(st,q,style=3):
    send(st.press.p,seamStyle=style)
    if style>=3 and q>=2254.:
        with patch.object(signet,'view',recenter(q,style)):signature(st,q,0)
    else:signature(st,q,0)
def panels(keys=(2350,2373,2411,2458,2476,2504,2535,2559,2604),styles=(0,3,4),gate=384):
    st=Return(Device(gate,1.5))
    h=gate*9//16
    board=Image.new('RGB',(len(styles)*(gate+5),len(keys)*(h+18)),(12,16,20))
    pen=ImageDraw.Draw(board)
    for row,k in enumerate(keys):
        for col,j in enumerate(styles):
            budget(ROOT)
            pic=st.lens.output(lambda t,tm:show(st,t*60.,j),k/60.)
            x=col*(gate+5);y=row*(h+18)
            board.paste(Image.fromarray(pic),(x,y));pen.text((x+1,y+h+1),f'{k}    {j}',(167,186,211))
    board.save(ROOT/'research/last-b.png')
if __name__=='__main__':panels()
