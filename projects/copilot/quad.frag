#version 430
uniform sampler2D icon;
uniform float opacity;
uniform vec3 ink;
uniform vec4 crop;
uniform vec3 mask;
uniform vec4 slit;
uniform vec2 window;
in vec2 uv;
out vec4 color;
void main(){
    vec4 raw=texture(icon,crop.xy+uv*crop.zw);
    if(raw.a<.004)discard;
    vec3 rgb=raw.rgb/max(.001,raw.a);
    if(ink.r>=0.)rgb=ink;
    float alpha=raw.a*opacity;
    if(slit.w>.0){
        vec2 p=gl_FragCoord.xy/window*vec2(1920.,1080.);
        float u=p.x-slit.x-(p.y-540.)*slit.z;
        float edge=abs(u)-slit.y;
        float aa=fwidth(edge);
        float r=1.-smoothstep(1.6,4.6+aa,abs(edge));
        float travel=exp(-pow(abs((p.y/1080.-slit.w)*5.8),2.));
        rgb=mix(rgb,mix(vec3(.58,.98,.44),vec3(.99,1.,.98),travel),r);
        alpha*=smoothstep(-aa,aa,edge);
    }
    if(mask.x>=0.){
        float y=(uv.y-mask.x)*mask.y;
        alpha*=smoothstep(0.,mask.z,y);
    }
    color=vec4(pow(clamp(rgb,0.,1.),vec3(2.2)),alpha);
}
