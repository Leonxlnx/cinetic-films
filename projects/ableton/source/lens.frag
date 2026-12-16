#version 430
in vec2 uv;
uniform sampler2D studio;
uniform float u_tap;
uniform float u_azimuth;
uniform float u_weight;
uniform float u_vignette;
uniform float u_flat;
uniform vec2 u_gate;
uniform vec3 u_bg;
layout(std430,binding=1) buffer Invalid{int flag;};
out vec4 fragColor;
// Signed CoC. A defocused foreground spreads past its own silhouette.
// A sharp edge in front of a distant surface remains sharp.
float clearPixel(vec4 c){
    return float(abs(c.a)<.000001 && dot(c.rgb,vec3(1))<.022);
}
vec3 bokeh(vec4 center){
    float px=u_gate.x;
    float back=clearPixel(center);
    float h=center.a;
    float local=textureLod(studio,uv,3.).a;
    float halo=max(0.,-local)*1.6;
    if(back>.5){
        vec2 o=vec2(4.5)/u_gate;
        vec2 k=o*vec2(1.,-1.);
        float m1=max(abs(textureLod(studio,uv+o,3.).a),abs(textureLod(studio,uv-o,3.).a));
        float m2=max(abs(textureLod(studio,uv+k,3.).a),abs(textureLod(studio,uv-k,3.).a));
        halo=max(abs(local),max(m1,m2));
    }
    float radius=min(.028,max(abs(h),halo));
    float size=radius*px;
    if(size<.65||u_tap<1.)return center.rgb;
    float taps=min(u_tap,max(6.,4.+size*1.56));
    // Each exposure samples a rotated aperture. The offsets are stable
    // from frame to frame to keep the highlights on the skin still.
    vec2 v=vec2(cos(u_azimuth),sin(u_azimuth));
    mat2 rot=mat2(-.73737,.67549,-.67549,-.73737);
    float level=clamp(log2(max(.01,size/sqrt(taps)))-.26,0.,4.);
    float spread=exp2(level)*.83;
    float centerWeight=mix(1.,.04,smoothstep(.78,4.87,size));
    vec3 acc=center.rgb*centerWeight;
    float mass=centerWeight;
    float nearCoverage=smoothstep(.25,1.19,-h*px);
    float focussed=1.-smoothstep(.85,2.1,abs(h)*px);
    for(float i=.5;i<taps;i+=1.){
        float rr=sqrt(i/taps)*size;
        vec2 p=v*rr/u_gate;
        v=rot*v;
        vec4 k=textureLod(studio,uv+p,level);
        // A coarse mip can mix a sharp surface into a distant disk.
        // Recover the depth discontinuity before integrating the disk.
        vec4 sharp=textureLod(studio,uv+p,0.);
        float mismatch=abs(k.a-sharp.a)*px;
        float refine=smoothstep(.89,2.86,mismatch);
        float bleed=refine*smoothstep(.05,1.71,h*px);
        k=mix(k,sharp,refine);
        float nRadius=abs(k.a)*px;
        float coverWidth=mix(spread,.82,refine);
        float reach=smoothstep(rr-coverWidth,rr+coverWidth,nRadius);
        float farSide=smoothstep(-1.7,.3,(k.a-h)*px);
        float cover=max(reach,farSide);
        float empty=smoothstep(.04,.87,1.-min(1.,nRadius))*float(dot(k.rgb,vec3(1.))<.034);
        float same=max(nearCoverage,max(cover,empty));
        float opacity=mix(same,reach,back)*(1.-.91*bleed);
        // Keep focused subjects crisp when only a farther plane is defocused.
        float forward=smoothstep(.3,1.4,-k.a*px)*reach;
        opacity=mix(opacity,forward,focussed*(1.-back));
        float w=clamp(max(opacity,.015),0.,1.);
        acc+=mix(k.rgb*w,mix(center.rgb,k.rgb,w),max(focussed,back));
        mass+=mix(w,1.,max(focussed,back));
    }
    return acc/max(.001,mass);
}
vec3 fog(float a){
 vec2 p=exp2(a)*.662/u_gate;
 vec2 d=p*vec2(-1,1);
 return (textureLod(studio,uv+p,a).rgb+textureLod(studio,uv-p,a).rgb+
       textureLod(studio,uv+d,a).rgb+textureLod(studio,uv-d,a).rgb)*.25;
}
void main(){
 vec4 tex=textureLod(studio,uv,0.);
 vec3 c=bokeh(tex);
 vec3 halo=.35*fog(2.6)+.25*fog(4.)+.24*fog(5.35)+.16*fog(6.7);
 c=.985*c+.015*halo+.056*max(halo-.22,vec3(0));
 c*=1.-u_vignette*dot(uv-.5,uv-.5);
 c=mix(c,tex.rgb,u_flat);
 if(any(isnan(c))||any(isinf(c))){atomicOr(flag,1);c=vec3(0);}
 fragColor=vec4(u_weight*clamp(c,0.,6.),u_weight);
}
