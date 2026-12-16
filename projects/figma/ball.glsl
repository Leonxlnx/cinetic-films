// The seam follows the two lobes of the sphericon-type baseball curve
// (a cos t + b cos 3t, 2 sqrt(ab) sin 2t, a sin t - b sin 3t).
uniform vec2 res;
uniform vec4 sphere;
uniform mat3 spin;
uniform vec4 crop;
uniform float lens;
uniform float pitch;
uniform float lift;
uniform float inkBlue;
uniform sampler2D textile;
uniform vec3 light;
uniform float squash;
uniform vec3 up;
const vec3 rimLight=vec3(.685,-.582,-.438);
const float radius=1.;
const float A=.86, B=.14;
float seamDistance(vec3 n,out vec3 across) {
    float q=1./(2.*sqrt(A*B));
    float u=n.y*q;
    float f=(1.-4.*B)*u+4.*B*B*u*u*u-n.x*n.x+n.z*n.z;
    vec3 g=vec3(-2.*n.x,q*(1.-4.*B+12.*B*B*u*u),2.*n.z);
    g-=dot(n,g)*n;
    float len=max(.35,length(g));
    across=g/len;
    return f/len;
}
vec3 world(vec3 n){return spin*n;}
// Resolve individual clumps in the two approaches to the lens and where
// the nap bunches against a surface. Keep printed poster fills unchanged.
float pileDetail(){
    return max(smoothstep(520.,775.,sphere.z),.74*(1.-smoothstep(.0,.41,lift)));
}
// A pressed ball forms a small flat patch against the hard court. Preserve
// volume after cutting the cap, and keep the apex registered to the camera.
float indentation(){
    return .34*max(0.,1.-squash)*(1.-smoothstep(.0,.13,lift));
}
vec2 radii(){
    float dent=indentation();
    float rise=squash+dent;
    float cap=2.*dent/rise;
    float fill=1.-.75*cap*cap*(1.-cap/3.);
    return vec2(inversesqrt(rise*fill),rise);
}
vec3 deform(vec3 p){
    vec2 r=radii();
    return p*r.x+up*((r.y-r.x)*dot(up,p)-indentation());
}
vec3 undeform(vec3 p){
    vec2 r=1./radii();
    return p*r.x+up*((r.y-r.x)*dot(up,p));
}
vec3 glint(vec3 n,vec3 e,float contact) {
    float k=dot(normalize(light),n);
    float rad=sqrt(max(0.,.26*k+.74*max(0.,k)+.2));
    float wrap=smoothstep(-.68,.22,k);
    float razor=smoothstep(.35,.8,dot(n,rimLight));
    float tip=pow(clamp(1.-dot(e,n),0.,1.),2.);
    float beauty=smoothstep(-.49,.97,k);
    vec3 base=mix(vec3(.215,.247,.057),vec3(.71,.81,.016),wrap);
    base=mix(base,vec3(.954,1.,.207),clamp(rad*.66+.33*beauty,0.,1.));
    float bounce=smoothstep(.15,.83,n.y)*(1.-smoothstep(-.92,.2,k));
    base+=mix(vec3(.133,.065,.028),vec3(.034,.12,.19),inkBlue)*bounce;
    base=mix(base,vec3(1.,1.,.59),.28*pow(beauty,6.));
    base+=vec3(.345,.34,.19)*razor;
    base=mix(base,vec3(1.,1.,.53),tip*(.61+.28*razor));
    return base*contact;
}
float clearance(vec3 n){
    return lift+squash+dot(deform(n),up);
}
float ground(vec3 n){
    float altitude=max(.0,clearance(n));
    return 1.-(1.-smoothstep(.0,.71,lift))*.84*exp(-altitude*3.23);
}
vec2 rotate2(vec2 xy,float a){
    return vec2(dot(vec2(cos(a),-sin(a)),xy),dot(vec2(sin(a),cos(a)),xy));
}
float diameter(){return (sphere.z+sphere.w)*res.x/1920.;}
vec2 project(vec3 n){
    n=deform(n);
    vec2 p=n.xy*sqrt(lens*lens-1.)/max(.05,lens-n.z);
    return sphere.xy+rotate2(p*sphere.zw,pitch);
}
bool clipped(vec2 p){return p.x<crop.x||p.y<crop.y||p.x>crop.z||p.y>crop.w;}
