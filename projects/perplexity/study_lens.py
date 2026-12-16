"""Offset the camera around the screen normal. Projection is orthonormal."""
from pathlib import Path
src=Path('cutaway.glsl').read_text(encoding="utf-8-sig")
def rep(a,b):
    global src
    if a not in src:raise ValueError(a[:80])
    src=src.replace(a,b)
rep('''const vec3 C=vec3(0.,1.,0.);''','''uniform float azimuth;
const vec3 C=vec3(0.,1.,0.);''')
rep('''    vec3 cam=vec3(scr.x,(scr.y-cut*s)/c,cut);
    vec3 dir=vec3(0.,s,-c);''','''    float ca=cos(azimuth),sa=sin(azimuth);
    float x=(scr.x-cut*sa)/ca;
    float y=(scr.y-(-x*sa+cut*ca)*s)/c;
    vec3 cam=vec3(x,y,cut);
    vec3 dir=vec3(sa*c,s,-ca*c);''')
rep('''vec2 project(vec3 p){return vec2(p.x,p.y*cos(pose)+p.z*sin(pose));}''','''vec2 project(vec3 p){
    float ca=cos(azimuth),sa=sin(azimuth);
    return vec2(p.x*ca+p.z*sa,p.y*cos(pose)+(-p.x*sa+p.z*ca)*sin(pose));
}''')
rep('''    float width=.0084;''','''    float width=.0084*pow(2220./radius,.43);''')
rep('''    vec3 together=vec3(.74,.91,1.)*(raw-dot12+soft1+soft2-softDot)+min(vec3(1.43),R*8.3)*(dot12+softDot);''','''    vec3 together=vec3(.74,.91,1.)*(raw-dot12+soft1+soft2-softDot)+min(vec3(1.43),R*8.3)*(dot12+softDot);
    // Specular extinction is evaluated in the overlap of the two bundles.
    // The material uses the spectral cavity response. Small spurious
    // residuals left by exaggerated separation are restrained near zero.''')
rep('''    float thin=stepSoft(1.,135.,control.x);''','''    float thin=stepSoft(1.,135.,control.x);''')
rep('''    return position''','''    return position''') if '    return position' in src else None
Path('study.glsl').write_text(src,encoding="utf-8")
