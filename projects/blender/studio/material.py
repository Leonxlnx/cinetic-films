"""The optical axis holds still through a dial match and Material Preview.
The new overmould is graded on its real HSV wheel and finished in the node
editor. Every swatch, slider value and highlight samples the same state.
"""
from direction import *

LEAF_TIMES=(493,496,499,502,505,508,511,514,518)
@cut(493,'Fit the diaphragm leaves')
def leaves(f,t):
    count=bisect.bisect_right(LEAF_TIMES,f)
    q=progress(t,493,534)
    sweep=out(t,493,528,2.4)
    p=replace(CLAY,stage=6.33+.038*(count-1)+.0001,chosen=10,
              az=mix(13.,-2.,sweep)-2*q,el=4.7-5.3*q,roll=-15.+17.*sweep+2.*q,
              aim=SLIT,dist=157.-19.*sweep,span=56.-10.*sweep+1.6*in_(t,524,534),
              iris=5.*smooth(t,515,534),cavity=.98,ridge=1.15,ui=1.8)
    return Plan(p,n=8,shutter=.38)

@cut(534,'Seat the mode dial')
def crown(f,t):
    q=progress(t,534,555)
    p=replace(CLAY,stage=7.39 if f<539 else 7.46,az=28.-33.*q,el=79.-25.*q*q,
              aim=KNOB,roll=-25+28*q,dist=149.-8*q,span=39.+11.*q*q,
              chosen=7,ui=1.82,cavity=.89,ridge=1.35)
    return Plan(p,n=8,shutter=.34)

@cut(555,'Machine the hot shoe and microphone returns')
def strip(f,t):
    q=progress(t,555,575)
    a=follow(t,555,575,.33)
    p=replace(CLAY,stage=7.74 if f<564 else 7.9,az=-37.+29.*q,el=52-14.*q,
              aim=(-11.+22.*a,1.9,34.2),dist=158.+8.*a,span=58.+22.*q,
              chosen=14 if f>=564 else 0,cavity=1.08,ridge=1.25,ui=1.95)
    return Plan(p,n=9,shutter=.46)

# All values displayed in the color editor come from this perceptual path.
START_GRIP='F67E3D'
END_GRIP='F65A18'
def color_pick(t):
    a=soft(t,806,831)
    b=soft(t,828,870)
    c=soft(t,862,882)
    return (blend(hsv(START_GRIP),(.074,.21,246/255),a)+
            (np.array((.041,.924,246/255))-np.array((.074,.21,246/255)))*b+
            (np.array(hsv(END_GRIP))-np.array((.041,.924,246/255)))*c)
def rubber(t):
    return .745-.539*soft(t,925,948)+.224*soft(t,945,963)
def material(t,**kw):
    p=replace(MAT,grip=cam.linear(hex_(*color_pick(t))),rough=rubber(t),
              tooth=0.,leafLight=1.53)
    return replace(p,**kw)
def view_mode(f,t):
    u=progress(t,575,698)
    v=out(t,575,618,2.65)
    a=smooth(t,661,722)
    q=CLAY if f<657 else material(t)
    return replace(q,stage=8.27 if f<584 else 9.,span=217.-3*v-7.*a,
            az=42.-26*v-6*u-37*a,el=28.-12*v-2*u+7*a,dist=301.-23.*v-19.*a,
            dest=(952.+8.*v,568.+6.*v),aim=(0.,-6.,1.1),chosen=6,
            gridOpacity=.79-.39*a,ui=1.73,edge=.934,cavity=.82 if f<657 else .46,ridge=1.58 if f<657 else 0.,swing=-4.+14.*a)
def view_cursor(t):
    if t<616:
        return curved(t,578,614,(1516,672),(1437,554),(1188,480),(960.,558.),follow)
    if t<657:
        return curved(t,623,648,(960.,558.),(1005,590),(1088,768),(1108.,882.),soft)
    return curved(t,661,697,(1108.,882.),(831.,915.),(416.,666.),(530.,461.),smooth)
def space(f,t):
    p=view_mode(f,t)
    def gui(c):
        E.full_view(c,p,caption='Identification ring')
        pos=view_cursor(t)
        if 616<=f<657:
            a=out(t,615,622,2.5)
            v=pos-np.array((960.,558.))
            hover=2 if v[1]>36. else -1
            E.shading_pie(c,960.,558.,2.72,1,hover,a,math.degrees(math.atan2(v[1],v[0])))
        E.pointer(c,*pos,1.98,contact(t,656))
    return Plan(p,gui,n=7,shutter=.39,graphics=3)
cut(575,'Review the model in Solid')(space)
cut(616,'Open the Shading pie')(space)
cut(657,'Switch to Material Preview')(space)

@cut(698,'Select the grip')
def overmould(f,t):
    a=follow(t,698,739,.53)
    q=progress(t,698,739)
    p=material(t,az=-12-36*a-4*q,el=16.+16.*a,aim=(-41.,-15.,18.),
               dest=(450.+416.*a+63.*q,586.+14.*a),span=124.-42.*a-9.*q,
               dist=231.-35*a,chosen=2,ui=1.58,edge=1.,swing=24.*q)
    def gui(c):
        q=curved(t,698,736,(530.,461.),(643.,739.),(839.,767.),(922.,768.),soft)
        E.pointer(c,*q,2.1,contact(t,698))
    return Plan(p,gui,n=7,shutter=.42,graphics=3)

NODE=(116.,700.,3.4)
WHEEL=(562.,62.,2.34)
SEAM=568.
def color_pointer(f,t,hsv_):
    swatch=np.array((686.,890.))
    x,y,z=WHEEL
    tip=np.asarray((x,y))+z*np.asarray(E.wheel_pos(*hsv_[:2]))
    if t<780:
        return curved(t,740,776,(922.,768.),(828.,768.),(713.,830.),swatch,follow)
    if t<806:
        return curved(t,780,805,swatch,(826.,752.),(747.,514.),tip,soft)
    if t<882:return tip
    return curved(t,882,902,tip,(740.,494.),(844.,711.),(814.,916.),soft)
def rubber_plate(f,t):
    q=progress(t,739,862)
    a=out(t,739,782,2.6)
    b=smooth(t,806,896)
    p=material(t,az=-57.+19.*a+11.*b,el=20.+5.*q,
               aim=(-44.,-16.,17.),dest=(1282.+24.*a,425.+66.*a),
               span=127.-21.*a-2.*q,dist=244.-28.*a,ui=1.89,gridOpacity=.27,
               swing=34.*q)
    return p
def shader_work(f,t):
    p=rubber_plate(f,t)
    hsv_=color_pick(f)
    xy=color_pointer(f,t,hsv_)
    picked=780<=f<902
    def gui(c):
        def field(cc):
            E.shader_ground(cc,0,SEAM,1920.,1082.-SEAM,29.,11.,7.)
            E.shader_header(cc,0,SEAM,1920.,1.69)
            dest=E.material_output(cc,1266.,655.,3.08)
            E.shader_node(cc,*NODE,START_GRIP,.04,.745,dest=dest)
        E.plate(c,'grip base color',field)
        E.start(c,*NODE)
        E.inset(c,105,47.7,126,18.6,hex_(*hsv_))
        if f>=768:E.box(c,105,47.7,126,18.6,None,3,'FFFFFF',.9)
        E.finish(c)
        if picked:E.picker(c,*WHEEL,*hsv_)
        E.pointer(c,*xy,2.21,contact(t,780)+contact(t,806,73))
    return Plan(p,gui,n=6,shutter=.42,graphics=2 if (742<=f<805 or 882<=f) else 1)
cut(739,'Work in the Shader Editor')(shader_work)
cut(780,'Choose Base Color in Perceptual HSV')(shader_work)
def roughness(f,t):
    q=progress(t,902,984)
    r=rubber(f)
    p=material(t,az=-43.+19.*q,el=17.+4.*q,aim=(-43.,-21.1,22.4),
               dest=(1330.-55.*q,706.+24.*q),span=53.-7.*q,dist=157.-18.*q,
               swing=60.-129.*q,ui=1.96)
    def gui(c):
        x,y,z=81.,82.,2.55
        def field(cc):
            E.shader_ground(cc,0,0,776.,1080.,26.,7.,6.)
            E.box(cc,775.,0,4.,1080.,'141414')
            E.clip(cc,0,0,775.,1080.)
            E.shader_node(cc,x,y,z,END_GRIP,.04,.745,dest=(1071.,271.))
            E.finish(cc)
        E.plate(c,'grip roughness',field)
        E.start(c,x,y,z)
        E.number(c,11.3,101-9.1,219.4,f'{r:.3f}','Roughness',rubber(t),924<=f<963,919<=f<966,h=18.2)
        E.finish(c)
        hit=(x+z*(11.3+219.4*rubber(t)),y+z*101.)
        if t<923:pt=curved(t,902,923,(581.,239.),(577.,296.),(504.,336.),hit,follow)
        else:pt=curved(t,965,984,hit,(380.,397.),(537.,368.),(617.,351.),smooth)
        E.pointer(c,*pt,2.13,contact(t,923,38),'slide' if 924<=f<963 else 'arrow')
    return Plan(p,gui,n=7,shutter=.38,graphics=2)
cut(902,'Drag Roughness for a satin finish')(roughness)

@cut(984,'Roll the satin highlight over the lands')
def satin(f,t):
    a=progress(t,984,1025)
    b=follow(t,984,1025,.5)
    p=material(t,az=-19.-32.*b,el=19.+21.*a,
               aim=(-45.,-19.,21.8+7.5*a),
               span=32.+14.*a,dist=131.+25.*a,roll=-8.+15.*b,swing=-24.-13.*a)
    return Plan(p,n=8,shutter=.39)

