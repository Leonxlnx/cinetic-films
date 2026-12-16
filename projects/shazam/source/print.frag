in vec2 q;
uniform sampler2D exposed;
uniform float timecode;
uniform float warmth;
uniform float gain;
uniform float flatStock;
uniform float scale;
out vec4 color;
float noise(vec2 p){
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
vec3 film(vec3 x){
    x=max(vec3(.0),x-.0075);
    x=(x*(1.73*x+.077))/(x*(1.88*x+.38)+.083);
    x=pow(max(x,0.),vec3(.453));
    return x;
}
void main(){
    vec2 p=q*2.-1.;
    vec2 uv=q;
    float d=dot(p,p*vec2(.72,.39));
    vec3 x=textureLod(exposed,uv,0.).rgb;
    vec3 soft=textureLod(exposed,uv,3.).rgb;
    vec3 halo=textureLod(exposed,uv,5.5).rgb;
    float flare=pow(smoothstep(.84,3.,max(halo.r,max(halo.g,halo.b))),2.);
    vec3 scatter=max(soft-.61,vec3(0.))*.124+max(halo-.82,vec3(0.))*.106;
    scatter+=vec3(.82,.655,.55)*flare*.07;
    x+=scatter*mix(1.,.017,flatStock);
    x*=vec3(1.03,1.,1.02)*scale*gain*(1.-d*.174);
    x=film(x);
    float y=dot(x,vec3(.299,.587,.114));
    x=mix(vec3(y),x,1.12);
    float grain=noise(gl_FragCoord.xy+timecode*13.72)-.5;
    x=x*.984+.008+grain*.015;
    color=vec4(clamp(x,0.,1.),1.);
}
