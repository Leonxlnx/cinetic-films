#version 430
in vec2 uv,form;
in vec3 where,frame;
in float opacity;
uniform sampler2D scene;
uniform sampler2DArray pages;
uniform vec3 eye,axis,head,up;
uniform float lens;
uniform vec2 resolution;
out vec4 color;
void main(){
    float r2=dot(uv,uv);
    if(r2>=1.||opacity<.037)discard;
    vec2 xy=vec2(form.y,-form.x)*uv.x+form*uv.y;
    float dz=sqrt(1.-r2);
    vec3 n=normalize(axis*xy.x+up*xy.y-head*dz);
    vec3 v=normalize(eye-where);
    vec3 ray=reflect(-v,n);
    float fresnel=.032+.968*pow(1.-max(0.,dot(v,n)),4.);
    vec2 q=gl_FragCoord.xy/resolution;
    vec2 ds=frame.x*lens/frame.y*vec2(.5,.888889);
    vec3 liquid=texture(scene,q-xy*ds*(.73+dz*1.06)).rgb;
    vec3 canyon=textureLod(pages,vec3(clamp(.5+.492*ray.xz,.0,1.),6.),1.8).rgb;
    float band=exp(-pow(abs(ray.x+.381*ray.y-.406*ray.z)*6.9,2.));
    float lamp=pow(max(0.,dot(n,normalize(vec3(-.368,.875,-.424)+v))),26.);
    float rim=smoothstep(.36,.86,r2);
    vec3 light=mix(liquid,canyon,.27+.65*fresnel);
    light=light*(.67+.26*frame.z)+vec3(1.,.924,.81)*(band*.658+lamp*1.04+rim*.244);
    float z=frame.y-frame.x*dz;
    gl_FragDepth=(65.-.024*65./z)/(65.-.024);
    float aa=clamp(fwidth(r2),.069,.88);
    color=vec4(light,opacity*(1.-smoothstep(1.-aa,1.,r2)));
}
