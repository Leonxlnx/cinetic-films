#version 330
uniform vec2 viewport,center,stretch;
uniform float radius,pixel,phase;
uniform vec3 pole;
flat in vec3 a,b;
flat in vec4 m,k;
out vec4 fragColor;
float sat(float x){return clamp(x,0.,1.);}
float sq(float x){return x*x;}
float bell(float x){return exp(-x*x);}
float cover(vec3 n,float z){
    float arc=acos(clamp(dot(n,pole),-.999999,.999999));
    float material=smoothstep(-.021,.031,arc-phase);
    float behind=smoothstep(.002,.047,n.z-z);
    return material*behind;
}
float covered(vec2 xy,float z){
    if(phase>=3.14159)return 0.;
    vec2 q=(xy-center)/(stretch*radius);
    float r=dot(q,q);
    if(r>1.)return 0.;
    float c=sqrt(max(0.,1.-r));
    vec3 n=normalize(vec3(q/stretch,c));
    return max(cover(n,z)*.92,cover(vec3(n.xy,-n.z),z)*.76);
}
vec3 microSurface(vec2 uv,float eta,float lens,float filament){
    float r=length(uv);
    float c=sqrt(max(.0,1.-dot(uv,uv)));
    vec3 n=normalize(vec3(uv,c)+vec3(0.,.0,.0001));
    vec3 ray=reflect(vec3(0.,.0,-1.),n);
    vec3 wet=refract(vec3(0.,0.,-1.),n,1./eta);
    vec3 opposite=normalize(n+wet*2.*abs(dot(n,wet)));
    vec3 outDir=refract(wet,-opposite,eta);
    // The same large silk and two strips as the room around the sphere.
    float soft=pow(sat(dot(normalize(vec3(-.69,-.39,.42)),ray)),4.);
    float strip=pow(sat(dot(normalize(vec3(.86,-.24,-.56)),ray)),17.);
    float rim=pow(sat(1.-c),2.);
    float focus=pow(sat(dot(normalize(vec3(-.39,-.66,-.36)),outDir)),6.);
    float key=bell((r-.78)/.19);
    vec3 col=vec3(.11,.18,.21)+vec3(.96,.96,.93)*soft*.99;
    col+=vec3(.72,.89,.98)*(strip+.49*rim+.27*key);
    col+=vec3(.79,.98,1.)*focus*.71;
    float bead=bell((uv.x-.22)/.42)*bell((uv.y-.51)/.28);
    col+=vec3(.85,.96,1.)*.61*bead;
    col=mix(col,vec3(.69,.86,.92),lens*.8+.17*filament);
    return clamp(col,0.,1.);
}
void main(){
    vec2 xy=gl_FragCoord.xy*pixel;
    vec2 ab=b.xy-a.xy;
    float along=sat(dot(xy-a.xy,ab)/max(.000001,dot(ab,ab)));
    vec3 u=mix(a,b,along);
    vec2 q=xy-u.xy;
    float d=length(q);
    float radiusPx=mix(m.x,m.y,along);
    float blur=max(.01,m.w);
    float edge=.67*pixel+.88*blur;
    float r=sqrt(radiusPx*radiusPx+.29*blur*blur);
    float focus=sat((blur+.46*pixel)/(radiusPx+.23*pixel));
    float energy=radiusPx/max(r,.34*pixel);
    energy=mix(energy*energy,energy,k.y);
    float opacity=1.-smoothstep(r-edge,r+edge,d);
    float glint=bell((d-r*.73)/max(.36*pixel,blur*.45));
    float bloom=bell(d/max(.76*pixel,1.53*r+.64*blur));
    float visible=(opacity*.89+glint*focus*.12+bloom*.084)*energy;
    if(visible<.003)discard;
    float occlusion=covered(xy,u.z);
    float strength=m.z*visible*(1.-occlusion);
    vec3 c=microSurface(q/max(.13,r),1.334,focus,k.y);
    c*=k.x;
    c+=vec3(.15,.16,.12)*glint*k.z;
    // Keep an optical edge instead of the flat points of a spray brush.
    fragColor=vec4(clamp(c,.0,1.),sat(strength));
}
