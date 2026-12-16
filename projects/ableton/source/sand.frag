#version 430
#include stage
uniform vec3 u_right;
uniform vec3 u_up;
uniform sampler2DShadow u_shadow;
in vec3 v_center;
in float v_foot;
in float v_depth;
in float v_tone;
in float v_angle;
in float v_size;
in float v_ao;
out vec4 fragColor;
float sandLight(vec3 world,vec3 N){
    vec4 projected=u_light*vec4(world+N*.00081,1.);
    vec3 q=projected.xyz/projected.w*.5+.5;
    q.z-=.000078;
    vec2 p=vec2(.00039,.00028);
    vec2 r=vec2(-p.y,p.x);
    float t=.2*texture(u_shadow,q);
    t+=.2*texture(u_shadow,q+vec3(p,0));
    t+=.2*texture(u_shadow,q-vec3(p,0));
    t+=.2*texture(u_shadow,q+vec3(r,0));
    t+=.2*texture(u_shadow,q-vec3(r,0));
    return t;
}
void main(){
    vec2 d=(gl_PointCoord*2.-1.)*1.12;
    d.y=-d.y;
    float axis=v_angle+2.7*v_tone;
    vec2 edge=vec2(cos(axis),sin(axis));
    vec2 perp=vec2(-edge.y,edge.x);
    float close=smoothstep(3.,16.,v_size);
    vec2 land=vec2(dot(d,edge),dot(d,perp));
    land.x*=1.+(.05+.38*v_tone)*close;
    // Irregular cut. The rotating pair of half spaces gives granules a
    // variety of silhouettes at macro scale without altering the far shot.
    float grain=fract(v_angle*11.431+.327*v_tone);
    float r=length(land);
    float rim=max(abs(land.x)*1.13,abs(land.y)*(1.09+.19*grain));
    rim=max(rim,dot(abs(land),vec2(.667,.849)));
    rim=max(rim,dot(land,vec2(-1.07,.62-.43*grain)));
    float extent=mix(r,max(r*.936,rim),close);
    if(extent>1.) discard;
    vec3 V=normalize(u_eye-v_center);
    vec3 L=normalize(u_key);
    vec3 local=vec3(land,sqrt(max(.002,1.-dot(land,land))));
    vec3 normal3=normalize(local);
    float side=3.5+grain*1.33;
    vec3 piece=normalize(floor(normal3*side+vec3(.39,.5,.5))+.09);
    local=normalize(mix(normal3,piece,close*.82));
    vec2 screen=local.x*edge+local.y*perp;
    vec3 N=normalize(u_right*screen.x+u_up*screen.y+V*local.z);
    float nv=max(0.,dot(N,V));
    float intensity=sandLight(v_center,N);
    float visibility=mix(.43,intensity,.76);
    vec3 low=vec3(.674,.217,.002);
    vec3 high=vec3(1.603,.72,.013);
    vec3 base=mix(low,high,v_tone);
    if(v_tone>.73)base=mix(base,vec3(1.26,.775,.128),.34);
    float diffuse=max(.0,dot(L,N));
    vec3 center=base*(vec3(.26,.26,.23)+vec3(1.,.945,.768)*1.71*diffuse*visibility);
    vec3 sideLight=normalize(vec3(.25,-.72,.38));
    center+=base*max(0.,dot(sideLight,N))*.41;
    float gloss=pow(max(0.,dot(N,normalize(L+V))),mix(9.,19.,close));
    center+=vec3(.97,.672,.221)*gloss*visibility*(.92+.83*close);
    center+=vec3(.15,.114,.051)*pow(max(.0,1.-nv),2.33)*close;
    float m=1.-smoothstep(max(.0,1.-.77/v_size),1.,extent);
    vec3 c=center*v_ao*(.38+.62*m)*v_foot;
    fragColor=vec4(c*u_dimmer,coc(v_depth));
}
