"""Compose a second art direction of the retracting liquid for still review."""
from machine import *
old_file=P/'ref/tear-flat.txt'
if not old_file.exists():old_file.write_text((P/'orb.glsl').read_text(encoding="utf-8-sig"),encoding='utf-8')
old=old_file.read_text(encoding='utf-8')
def between(a,b,text,x):
    i=x.index(a)
    j=x.index(b,i)
    return x[:i]+text+x[j:]
x=between('struct Hole','vec4 render','''// Filaments catch the studio's narrow kicker only as the cylindrical meniscus
// turns toward it. Its tube radius grows from the area of film it absorbs.
struct Hole{float alive; vec3 rim; float border;};
vec3 rolledLight(vec3 tangent,float dist,float tube,float px,float phi,float h){
    vec3 cam=vec3(0.,0.,1.);
    vec3 right=normalize(cross(tangent,cam)+vec3(1.e-7,0.,0.));
    vec3 look=normalize(cross(right,tangent));
    float l=clamp(dist/max(.0001,tube),-.999,.999);
    vec3 n=l*right+sqrt(1.-l*l)*look;
    vec3 r=reflect(-cam,n);
    float ci=max(.0,n.z);
    float fres=.02039+.97961*pow(1.-ci,5.);
    // The basic ray through the water cylinder. Removing the axial
    // component gives the exit chord in the circular cross-section.
    vec3 inner=refract(-cam,n,.74963);
    vec3 cut=inner-dot(inner,tangent)*tangent;
    vec3 farSide=normalize(n-2.*dot(cut,n)/max(.0001,dot(cut,cut))*cut);
    vec3 reflected=refract(inner,-farSide,1.334);
    float silk=pow(sat(dot(normalize(vec3(-.69,-.32,.42)),r)),3.);
    float bounce=pow(sat(dot(normalize(vec3(.84,.24,.14)),r)),5.);
    float rim=pow(sat(dot(normalize(vec3(-.47,-.53,-.42)),reflected)),17.);
    float edge=pow(sat(dot(normalize(vec3(.89,.43,-.29)),reflected)),8.);
    float kicker=card(r,vec3(-.94,-.4,-.54),vec2(.068,.84),.30,.078);
    float window=card(r,vec3(-.635,-.45,.58),vec2(.415,.26),-.375,.071);
    float strip=card(r,vec3(.89,.01,-.72),vec2(.122,.7),-.34,.091);
    vec3 key=vec3(.95,.97,1.)*(2.33*silk+6.6*window+11.41*kicker);
    key+=vec3(.71,.91,1.)*(1.56*bounce+4.71*strip+.34);
    vec3 film=vec3(.038,.061,.084)+.48*key*(.26+fres);
    film+=(.44*edge+rim)*vec3(.8,.96,1.)*(1.-fres);
    // At subpixel width, integrate a small amount of room light.
    float tiny=stepSoft(1.47,.38,tube/px);
    film=mix(film,vec3(.244,.325,.392)+key*.062,tiny*.71);
    float filament=sq(sin(phi*4.+h*2.+.94));
    float spark=pow(max(0.,sin(phi*59.-h)),8.);
    return film*(.6+.54*filament+.63*spark);
}
Hole advancing(vec3 n,vec3 start,float px,float progress,float f){
    if(progress<=0.)return Hole(1.,vec3(0.),0.);
    if(progress>=1.)return Hole(0.,vec3(0.),0.);
    float theta=progress*PI;
    float arc=acos(clamp(dot(n,start),-.999999,.999999));
    float haze=px/(abs(n.z)+.27);
    vec3 ax=normalize(cross(start,vec3(0.,1.,0.)));
    vec3 ay=cross(ax,start);
    float phi=atan(dot(n,ay),dot(n,ax));
    float jitter=(sin(phi*21.+theta*2.4)+.47*sin(phi*47.-theta*9.)+.31*cos(phi*83.+theta*3.8));
    float envelope=sin(theta)*smoothstep(.0,1.04,theta);
    float medium=sin(phi*5.-3.4*theta)+.36*cos(phi*9.+theta*3.4);
    float dist=arc-theta+.012*envelope*jitter+.021*sin(theta)*medium;
    float width=clamp(.00413*sqrt(tan(theta*.5)),.00045,.016);
    width*=.97+.16*jitter+.077*sin(phi*9.+theta*6.);
    float alive=stepSoft(-haze,haze,dist);
    float wave=bell((dist-.026)*44.)*.73+bell((dist-.056)*70.)*.36;
    wave*=stepSoft(.01,.13,progress)*stepSoft(1.,.876,progress);
    if(abs(dist)>max(.025,width*4.)+haze)return Hole(alive,vec3(0.),wave);
    // Arc-length to screen-normal distance for the projected tube.
    vec3 tangent=normalize(cross(start,n)+vec3(1.e-6,0.,0.));
    float projected=dist*clamp(abs(n.z)/max(.03,length(tangent.xy)),.25,1.);
    float edge=stepSoft(width+.76*px,width-.76*px,abs(projected));
    edge*=sat(width*1.72/px);
    if(edge<=.001)return Hole(alive,vec3(0.),wave);
    vec3 col=rolledLight(tangent,(f*2.-1.)*projected,width,px,phi,theta)*edge;
    return Hole(alive,col,wave);
}
''',old)
x=x.replace('depth=filmThickness(n,u,q,px,c);','depth=filmThickness(n,u,q,px,c)+h1.border*38.;')
x=x.replace('''vec2 z=body(vec2(-u.x,u.y)+vec2(1.3,-.74),tt*.67);
        backD=clamp(413.+n.y*138.+z.y*143.+55.*z.x,4.,1300.);''','''vec2 uv=rotate(-.13)*vec2(-u.x,u.y)+vec2(.26,.108);
        vec2 z=body(uv,tt*.73+1.6*nextPop);
        backD=clamp(depthNm(uv,z)-26.+47.*h2.border+26.*n2.y,4.,1300.);''')
x=between('    float rearLight=.044','    vec3 k=(vec3', '''    float rearLight=.044+.119*sq(grazing);
    vec3 rear=back*rearLight;
    rear*=1.-.51*grade*shearShade;
    rear*=vec3(.63,.91,1.12);
    if(nextPop>0.&&h1.alive<.999&&h2.alive>0.){
        // The flipped far wall is a concave mirror. The kicker on the
        // right of the sphere sweeps across the left side of this image.
        vec3 reflection=reflect(vec3(0.,0.,-1.),n2);
        reflection.xz=rotate(light-.10+.07*nextPop)*reflection.xz;
        float narrow=card(reflection,vec3(.84,-.13,-.57),vec2(.032,.72),.36,.018);
        float slit=card(reflection,vec3(.86,-.14,-.46),vec2(.009,.75),.36,.005);
        float shape=card(reflection,vec3(-.75,-.24,.79),vec2(.7,.202),-.43,.053);
        float grid=card(reflection,vec3(-.75,-.24,.79),vec2(.008,.248),-.43,.009);
        float opposing=card(reflection,vec3(-.31,-.85,.56),vec2(.35,.38),-.52,.16);
        float glow=pow(sat(dot(normalize(vec3(.34,-.67,.66)),reflection)),3.1);
        float shine=pow(sat(dot(normalize(vec3(-.36,.91,.12)),reflection)),2.);
        float key=2.79*narrow+1.7*slit+.94*shape*(1.-grid);
        float room=.178+.84*glow+.45*shine+.71*opposing;
        vec3 wet=(back+vec3(.004,.008,.01))*vec3(.84,.96,1.03)*(key+room);
        wet+=vec3(.027,.031,.034)*key;
        // A little light collects at the film edge before the tube.
        wet+=h2.border*(.14*back+vec3(.004,.006,.007));
        rear+=(1.-h1.alive)*wet;
    }
    rear*=1.-.84*pow(grazing,4.);
    result=result*h1.alive+rear*h2.alive*sq(1.-.21*h1.alive)+h1.rim*1.11+h2.rim*.83;
''',x)
(P/'orb.glsl').write_text(x,encoding='utf-8')
sp=P/'spray.py'
old_sp=P/'ref/spray-gentle.txt'
if not old_sp.exists():old_sp.write_text(sp.read_text(encoding='utf-8-sig'),encoding='utf-8')
text=old_sp.read_text(encoding='utf-8')
text=text.replace('r.uniform(.079,.214)','r.uniform(.098,.253)')
text=text.replace("k=s.size*r*(.43+.57*smooth(d,0.,s.age))","k=1.21*s.size*r*(.52+.48*smooth(d,0.,s.age))")
text=text.replace("k0=max(.13,k*.34)","k0=max(.19,k*.41)")
sp.write_text(text,encoding='utf-8')
