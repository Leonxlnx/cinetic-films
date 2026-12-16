"""Carry the front slice visibly away and reserve color at the probe."""
from pathlib import Path
p=Path("study.glsl")
src=p.read_text(encoding="utf-8-sig")
def rep(a,b):
    global src
    if a not in src:raise ValueError(a[:80])
    src=src.replace(a,b)
rep('''    float d=control.x+(depthNm(u,p)-507.)*extra.y;''','''    float calibrated=stepSoft(.01,.37,length(n.xz));
    float d=control.x+(depthNm(u,p)-507.)*extra.y*calibrated;''')
rep('''    vec3 env=vec3(.042,.083,.115);''','''    vec3 env=vec3(.071,.109,.137);''')
rep('''    env+=vec3(.91,.97,.99)*key*2.39+vec3(.81,.94,1.)*side*1.17;''','''    env+=vec3(.91,.97,.99)*key*2.97+vec3(.81,.94,1.)*side*1.39;
    float bounce=pow(sat(dot(normalize(vec3(.028,-.48,.78)),r)),3.);
    env+=vec3(.77,.93,.97)*bounce*.34;''')
rep('''    if(style==1||style==2)lamp=mix(lamp,heroLight(q,n),.87);''','''    if(style>0)lamp=mix(lamp,heroLight(q,n),.87);''')
rep('''    vec3 color=lamp*(R*1.26+(style==1||style==2?.019:.0044)*thin)*grad;''','''    vec3 color=lamp*(R*1.26+(style>0?.019:.0044)*thin)*grad;''')
rep('''    vec3 n=normalize(surf-C);
        if(dot(q.o-C,q.v)<0.){''','''    vec3 n=normalize(surf-C);
        if(dot(q.o-C,q.v)<0.){''')
rep('''vec3 shot(vec2 xy){''','''vec4 frontCap(vec2 xy){
    // Material retained on the observer's side of the cutting plane. The
    // near root has negative parameter exactly when the ray pierced that
    // cap on its way to the cut. In the lower silhouette, both roots may
    // lie before the plane, so testing a projected disc would be incorrect.
    View q=setup(xy);
    float cut=extra.w;
    float pixelSize=q.pix;
    vec2 scr=q.scr-project(C);
    float x=q.o.x;
    float outer=1.+.00117*extra.y*rough(vec2(x,.5),time*.93);
    float crest=outer-length(scr);
    if(crest< -pixelSize||cut>=1.002)return vec4(0.);
    vec2 pair=roots(q.o,q.v,outer);
    float facing=dot(C-q.o,q.v);
    float cutDist=outer-length(q.o-C);
    float aa=pixelSize*max(.17,length((q.o-C).xy))*(.5+.5*cos(pose));
    float edge=stepSoft(-aa,aa,cutDist);
    float whole=stepSoft(aa,-aa,facing);
    float coverage=max(edge,whole)*stepSoft(-.7*pixelSize,.7*pixelSize,crest);
    if(coverage<=0.)return vec4(0.);
    vec3 surf=q.o+q.v*pair.x;
    vec3 n=normalize(surf-C);
    vec3 color=terrain(q,surf,n,max(.0,surf.z-cut));
    float key=stepSoft(.0,.086,1.-cut);
    color+=boundary(q,cutDist,.71,time+.13)*key*(1.-whole);
    color+=vec3(.072,.148,.17)*bell(crest/max(pixelSize,.0011));
    vec3 diff=transfer(color);
    vec3 back=abyss(xy);
    vec3 rgb=back+(1.-back)*diff;
    return vec4(rgb,coverage);
}
vec3 shot(vec2 xy){''')
rep('''    vec2 xy=world;
    vec3 result''','''    vec2 xy=world;
    if(style==3){
        vec4 c=frontCap(xy);
        fragColor=vec4(dither(c.rgb,gl_FragCoord.xy),c.a);
        return;
    }
    vec3 result''')
p.write_text(src,encoding="utf-8")
p=Path("ui.py");src=p.read_text(encoding="utf-8-sig")
rep('''    if v<1:txt(c,'Best',w-106,0,14.2,MUTE,461,'r',1-v)
    if v>0:
        icon(c,'high',w-143,0,MUTE,v)
        txt(c,'High',w-106,0,14.2,MUTE,461,'r',v)''','''    # The outgoing value clears the baseline before the effort name
    # enters it. A moving control must not overlay two option names.
    with crop(c,w-162,-10.65,60.,21.3):
        if v<1:txt(c,'Best',w-106,-22.3*v,14.2,MUTE,461,'r',1.)
        if v>0:
            icon(c,'high',w-143,22.3*(1.-v),MUTE,1.)
            txt(c,'High',w-106,22.3*(1.-v),14.2,MUTE,461,'r',1.)''')
p.write_text(src,encoding="utf-8")
p=Path("computer.py")
src=p.read_text(encoding="utf-8-sig")
rep('''    r=mix(252.,294.,h)
    cy=535.+194.*h''','''    r=mix(252.,389.,h)
    cy=535.+266.*h''')
rep('''                style=1,shift=0.,seed=1,quality=2,''','''                style=1,shift=0.,seed=1,azimuth=0.,quality=2,''')
rep('''def cut(s):
    f=s.f''','''def split(f,base):
    # The front hemisphere falls toward the lens and exits while the still
    # illuminated back shell retains the circle of the original specimen.
    v=norm(f,1081.,1158.)
    t=v**1.91
    r=base['radius']*(1.+.20*t)
    pose=base['pose']-.62*t
    roll=base['squeeze']-.21*t
    x0,y0=base['center']
    xp=x0-base['radius']*cos(base['pose'])*sin(base['squeeze'])
    yp=y0+base['radius']*cos(base['pose'])*cos(base['squeeze'])
    xp+=35.*t
    yp+=954.*t
    return {**base,'style':3,'backdrop':0.,'radius':r,'pose':pose,'squeeze':roll,
            'center':(xp+r*cos(pose)*sin(roll),yp-r*cos(pose)*cos(roll))}

def cut(s):
    f=s.f''')
rep('''        s.lay('cutaway',**cfg)
        visible=smooth(f,1138.,1107.)''','''        s.lay('study',**cfg)
        if 1077.<=f<1161.:s.lay('study',**split(f,cfg))
        visible=smooth(f,1118.,1091.)''')
p.write_text(src,encoding="utf-8")
p=Path("boards.py");src=p.read_text(encoding="utf-8-sig")
rep('''if __name__=="__main__":''','''def split_b(ed):
    page(ed,'split-b',series('computer',[1047,1098,1112,1127,1149,1183]),width=569,native=[3])
if __name__=="__main__":''')
p.write_text(src,encoding="utf-8")
