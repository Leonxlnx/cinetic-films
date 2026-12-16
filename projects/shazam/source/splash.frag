flat in vec3 displacement;
flat in vec4 marble;
flat in vec3 slant;
uniform sampler2D plate;
out vec4 color;
vec4 beadLight(vec3 r,float offset,out float depth){
    depth=1.;
    vec3 off=eye-marble.xyz-offset*displacement;
    vec3 along=stage[1];
    float tilt=slant.x;
    vec3 os=off+along*dot(off,along)*(tilt-1.);
    vec3 rs=r+along*dot(r,along)*(tilt-1.);
    float a=dot(rs,rs),b=dot(os,rs);
    float h=b*b-a*(dot(os,os)-marble.w*marble.w);
    if(h<=0.)return vec4(.0);
    float t=(-b-sqrt(h))/a;
    if(t<.024)return vec4(.0);
    vec3 surface=eye+r*t;
    vec3 delta=os+rs*t;
    vec3 n=norm(delta+along*dot(delta,along)*(tilt-1.));
    vec3 ray=refract(r,n,.7502);
    vec3 exitpoint=delta+ray*(-2.*dot(delta,ray));
    vec3 pass=refract(ray,-norm(exitpoint),1.333);
    if(dot(pass,pass)<.01)pass=reflect(r,n);
    float nd=sat(-dot(r,n));
    vec3 reflected=reflect(r,n);
    float rim=pow(1.-nd,2.12);
    vec2 current=gl_FragCoord.xy/size;
    float glass=step(slant.z,-2.);
    vec2 shift=(transpose(stage)*n).xy;
    vec2 distorted=current-mix(.39,.187,glass)*shift*vec2(.55,.95);
    vec3 behind=textureLod(plate,clamp(distorted,.01,.99),0.).rgb;
    vec3 water=mix(bath(pass,1.22),behind,.70);
    vec3 glint=bath(reflected,1.7);
    vec3 c=mix(water,glint,.137+.68*rim);
    c+=pow(sat(dot(light,reflected)),51.)*vec3(3.21,3.54,4.07);
    c+=pow(sat(dot(light,pass)),72.)*vec3(.54,.91,1.05);
    c+=vec3(.31,.41,.62)*pow(sat(dot(stage[1],n)),8.);
    c+=.22*rim;
    if(glass>0.){
        vec2 shift2=current-.051*shift*vec2(.55,.95);
        vec3 under=textureLod(plate,clamp(shift2,.003,.997),0.).rgb;
        c=mix(c,under,.33*nd);
        c*=1.-.49*pow(sat(.9-shift.y),3.)*rim;
        c+=pow(sat(dot(normalize(vec3(-.25,.84,.48)),vec3(shift,nd))),27.)*1.6;
    }
    vec4 pos=project(surface);
    depth=.5+.5*pos.z/pos.w;
    return vec4(c,1.);
}
void main(){
    vec3 r=gaze();
    float velocity=length(displacement);
    float pixels=velocity*lens*.5*size.x/max(.024,length(eye-marble.xyz));
    int n=int(clamp(ceil(pixels*1.31),1.,9.));
    float front=1.;
    vec4 integrated=vec4(.0);
    for(int k=0;k<n;k++){
        float depth;
        float offset=(float(k)+.5)/float(n)-.5;
        integrated+=beadLight(r,offset,depth);
        front=min(front,depth);
    }
    if(integrated.a<.5)discard;
    gl_FragDepth=front;
    color=vec4(integrated.rgb/integrated.a,slant.y*integrated.a/float(n));
}
