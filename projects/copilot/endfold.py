"""Two final pressings. The center flattens on the last beat."""
from signet import *
from unittest.mock import patch
import press

def insert(name):
    txt=source(name)
    if name not in ('press.vert','press.frag'):return txt
    txt=txt.replace('void main()',source('endfold.glsl')+'\nvoid main()')
    if name=='press.vert':
        txt=txt.replace('        where=q;\n        verso.zw', '''        if(seamStyle>0){
            float z=time*60.;
            float t=settleRoll(k,z);
            float roll=sin(3.14159265*e);
            float compressed=smoothstep(.72,1.,progress);
            float bow=sin(3.14159265*verso.y);
            q.z+=(odd?-1.:1.)*roll*compressed*t*(4.4+4.4*bow);
        }
        where=q;
        verso.zw''')
    else:
        a=txt.index('        float flex=clamp(')
        b=txt.index('        if(kind>0&&kind!=5)',a)
        revised='''        float flex=clamp(verso.w+tension,0.,1.);
        float score=1.-smoothstep(.0,max(.009,14.*fwidth(verso.x)),edge);
        if(seamStyle==0){
            matte*=1.-flex*(.085*(.5+.5*band)+.22*score+.04*seam);
            matte+=vec3(.11)*gleam*flex;
        }else{
            float f=time*60.;
            float at=floor(verso.x*12.+.5)/12.;
            float read=smoothstep(2326.,2367.,f);
            float hold=settleRoll(at,f);
            float splash=flashRoll(at,f);
            float relief=mix(flex,hold,read);
            float paper=clamp((back.g-.16)/.72,.0,1.);
            float creased=pow(max(.0,1.-edge*2.),1.84);
            float access=abs(verso.y-.5);
            float clear=mix(.63,1.,smoothstep(.071,.23,access));
            float zone=.5+.5*cos(verso.x*37.699111843);
            float tone=.082*zone+.16*score+.041*creased;
            if(seamStyle==2)tone=.138*zone+.246*score+.05*creased;
            matte*=1.-relief*tone*clear;
            float fire=smoothstep(.02,.31,access);
            float bright=splash*(.065+.224*score)*(.035+.965*fire);
            vec3 tint=side<0.?vec3(.83,.69,1.):vec3(.72,1.,.51);
            matte+=tint*bright*(.33+.67*paper);
            matte+=vec3(.11)*gleam*flex*(1.-read);
        }
'''
        txt=txt[:a]+revised+txt[b:]
    return txt
class Seam(Stage):
    def __init__(self,lens):
        with patch.object(press,'source',insert):super().__init__(lens)
def show(st,q,style):
    send(st.press.p,seamStyle=style)
    signature(st,q,0)
def panels(keys,styles=(0,1,2),gate=384):
    st=Seam(Device(gate))
    h=gate*9//16
    board=Image.new('RGB',(len(styles)*(gate+5),len(keys)*(h+18)),(12,16,20))
    pen=ImageDraw.Draw(board)
    for row,k in enumerate(keys):
        for col,j in enumerate(styles):
            budget(ROOT)
            pic=st.lens.output(lambda t,tm:show(st,t*60.,j),k/60.)
            x=col*(gate+5);y=row*(h+18)
            board.paste(Image.fromarray(pic),(x,y));pen.text((x+1,y+h+1),f'{k}    {j}',(167,186,211))
    board.save(ROOT/'research/last-a.jpg',quality=97,subsampling=0)
if __name__=='__main__':panels([2328,2357,2392,2425,2452,2468,2484])
