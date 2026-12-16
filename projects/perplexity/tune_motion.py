"""Improve depth on the separated cap and clear margins on the control."""
from pathlib import Path
p=Path("study.py")
s=p.read_text(encoding="utf-8-sig")
s=s.replace("class Path:","class OpticalPath:").replace("return Path(a,b,c,","return OpticalPath(a,b,c,")
s=s.replace("P_Y=205.","P_Y=178.")
s=s.replace("x,y=694.,934.+41.*(1.-a)","x,y=744.,975.+41.*(1.-a)")
s=s.replace("with crop(c,180.,862.,1050.,113.):","with crop(c,180.,862.,1050.,144.):")
s=s.replace("cam.intercept(path.b,path.through,934.)","cam.intercept(path.b,path.through,975.)")
s=s.replace("limits(cam,path,233.)","limits(cam,path,209.)")
p.write_text(s,encoding="utf-8")
p=Path("computer.py")
s=p.read_text(encoding="utf-8-sig")
s=s.replace("curve(f,1073.,1159.,(.34,.0,.22,1.))","curve(f,1062.,1129.,(.37,.0,.22,1.))")
s=s.replace("    v=norm(f,1081.,1158.)","    v=norm(f,1093.,1165.)")
s=s.replace("    t=v**1.91","    t=v**1.59")
s=s.replace("    pose=base['pose']-.62*t","    pose=min(1.288,base['pose']+.63*curve(f,1097.,1149.,(.28,.11,.24,1.)))")
s=s.replace("    roll=base['squeeze']-.21*t","    roll=base['squeeze']-.087*t")
s=s.replace("curve(f,1112.,1155.,(.47,.0,.21,1.))","curve(f,1103.,1152.,(.47,.0,.21,1.))")
s=s.replace("if 1077.<=f<1161.:","if 1063.<=f<1168.:")
s=s.replace("visible=smooth(f,1118.,1091.)","visible=smooth(f,1094.,1076.)")
p.write_text(s,encoding="utf-8")

p=Path("orb.glsl")
src=p.read_text(encoding="utf-8-sig")
def rep(a,b):
    global src
    if a not in src:raise ValueError(a[:80])
    src=src.replace(a,b)
rep('''uniform sampler2D negative;''','''uniform sampler2D negative,signature;''')
rep('''    vec3 bg=abyss(xy);
    float px=pixel/r;''','''    vec3 bg=abyss(xy);
    vec3 backPlate=bg;
    if(style==4){
        bg=mix(bg,coal,extra.x);
        float mark=textureLod(signature,world/viewport,0.).x;
        backPlate=mix(bg,ivory,mark);
    }
    float px=pixel/r;''')
rep('''return vec4(bg,backdrop>0.?1.:0.);''','''return vec4(backPlate,backdrop>0.?1.:0.);''')
rep('''    return vec4(mix(bg,rgb,alpha),backdrop>0.?1.:alpha*present);''','''    if(style==4)return vec4(mix(backPlate,rgb,alpha*present),1.);
    return vec4(mix(bg,rgb,alpha),backdrop>0.?1.:alpha*present);''')
rep('''        rearLight+=shaped*.57+(1.-h1.alive)*(.135+.25*pow(sat(dot(n,normalize(vec3(-.5,-.51,1.)))),3.));''','''        rearLight+=(1.-h1.alive)*(shaped*.57+.162+.37*pow(sat(dot(n,normalize(vec3(-.5,-.51,1.)))),3.));''')
rep('''    result=result*h1.alive+rear*h2.alive*sq(1.-.21*h1.alive)+h1.rim*1.23+h2.rim*.62;''','''    float wet=smoothstep(.03,.82,nextPop);
    vec3 wetRear=vec3(.014,.019,.021)*(1.-h1.alive)*h2.alive*wet;
    result=result*h1.alive+(rear+wetRear)*h2.alive*sq(1.-.21*h1.alive)+h1.rim*1.23+h2.rim*.74;''')
p.write_text(src,encoding="utf-8")
p=Path("frame.py")
src=p.read_text(encoding="utf-8-sig")
rep('''    def close(self):
        self.stage.shutdown()''','''    def close(self):
        for v in self.assets.values():
            if hasattr(v,'close'):v.close()
        self.stage.shutdown()''')
p.write_text(src,encoding="utf-8")
