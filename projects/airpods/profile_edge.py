"""One-to-one geometry diagnostics for a 68-pixel macro crop."""
import core
from cut import *
import argparse
from PIL import ImageDraw

def crop(f,cx,cy,scale):
    b=f/FPS/BEAT
    q=u(b,0,4)
    release=s(b,2.1,4.)
    p=R(18.-12.*q,162.-23.*q,-52.+14.*q)
    track=vec(-1.879,3.54,-.304)
    m=atpoint(p,track,(.06+.54*q,.09+.12*q,0))
    h=zoom(1.08,1.83,.56*q+.44*release)
    lens=Lens(640,4)
    template=core.shader
    def debug(name):
        s=template(name)
        if name!='pod.frag':return s
        return s.replace('uniform int part,wire;', 'uniform int part,wire,display;').replace('outColor=vec4(clamp(result',"""
        if(display==1)result=mat==2?vec3(.8,.0,.0):mat==7?vec3(.0,.05,.73):mat==6?vec3(.0,.57,.0):mat==8?vec3(.51,.0,.47):vec3(.17);
        if(display==2)result=base*diffuse*ao*(1.-F)*bounce*visibility;
        if(display==3)result=vec3(min(1.,.017*bend),facing,glossy);
        if(display==4)result=vec3(sat(2.4*length(fwidth(n))),F,ao);
        if(display==5)result=vec3(.5+.5*n);
        outColor=vec4(clamp(result""")
    core.shader=debug
    sensor=Pods(lens,joined_edges=True)
    view=S(scale,scale,1.)@T(1.-2.*cx/1920.,2.*cy/1080.-1.,0.)
    core.project=lambda h,d:view@project(h,d)
    panel=Image.new('RGB',(1298,3*386+6),(11,12,16));pen=ImageDraw.Draw(panel)
    for k,key in enumerate(['Visual','Material','Diffuse','Bend   /   facing   /   gloss','Variation   /   Fresnel   /   AO','Normal']):
        budget(HERE)
        lens.begin(-1.,.31)
        bind(sensor.p,display=k)
        sensor.draw({0:m},h,9.4,t=f/FPS,key=.32+.54*s(b,-.7,2.9),warm=1.84,contrast=2.93,rig=-31.+24.*q)
        pic=Image.fromarray(np.ascontiguousarray(lens.end(t=f/FPS,bloom=0.,noise=0.)))
        x=6+k%2*646;y=6+k//2*386
        panel.paste(pic,(x,y))
        pen.text((x,y+362),key,(221,223,227))
    panel.save(CHECK/f'profile-{f}.png',compress_level=2)
if __name__=='__main__':
    crop(17,113,548,28.)
