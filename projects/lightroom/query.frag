#version 430
in vec2 uv;
in vec3 localPos;
in float openness;
in vec3 paper;
flat in int glyph;
uniform float cut,seconds;
uniform vec2 gate;
uniform int style;
uniform sampler2DArray title;
out vec4 color;
void main(){
    if(glyph==9&&uv.y>cut)discard;
    float d=texture(title,vec3(uv,float(glyph))).r;
    float px=max(fwidth(d),.68);
    float cover=clamp(d/px+.5,0.,1.);
    if(cover<.002)discard;
    vec2 pos=gl_FragCoord.xy/gate;
    float k=float(glyph);
    bool upper=glyph<3;
    float angle=paper.x;
    float shade=exp(-abs(angle-.247)*10.);
    float flash=exp(-abs(angle-.463)*24.);
    vec3 edge=vec3(.048,.36,.91);
    float rim=exp(-max(.0,d/px)*1.3);
    vec3 ink=vec3(.00098,.0062,.031);
    vec3 paperColor=vec3(.98,1.05,1.16);
    vec3 finish=upper?paperColor:ink;
    if(style==1)finish=ink;
    if(style==2)finish=vec3(1.05,1.13,1.21);
    vec3 face=mix(paperColor,finish,smoothstep(.35,.91,angle));
    vec3 back=vec3(.011,.036,.13);
    vec3 c=mix(back,face,smoothstep(-.22,.28,angle));
    float specular=abs(1.-openness);
    c+=edge*shade*.89+vec3(1.12,.91,.68)*flash;
    c+=edge*rim*(.026+.56*specular);
    c*=1.-.19*specular;
    color=vec4(c,cover);
}
