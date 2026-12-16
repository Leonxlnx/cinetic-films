#version 430
in vec3 localPos;
in vec3 unitNormal;
in vec3 pos;
in vec2 st;
in vec2 screenPos;
flat in int kind;
uniform vec4 anchor;
uniform vec3 orb;
uniform float strain;
out vec4 outColor;
float sat(float v){return clamp(v,0.,1.);}
float studio(vec3 r){
    float diagonal=dot(r,normalize(vec3(.83,-.44,.19)));
    float a=1.-smoothstep(.07,.24,abs(diagonal-.24));
    float b=1.-smoothstep(.012,.065,abs(dot(r,normalize(vec3(-.25,.84,.19)))+.26));
    float c=smoothstep(.71,.95,dot(r,normalize(vec3(-.56,-.63,.43))));
    return .57*a+.22*b+.77*c;
}
void main(){
    vec3 n=normalize(unitNormal);
    vec3 eye=normalize(vec3(0.,0.,anchor.w)-pos);
    vec3 key=normalize(vec3(-.44,-.72,.56));
    float lit=dot(n,key);
    float crisp=.46+.54*smoothstep(-.46,.92,lit);
    float gloss=studio(reflect(-eye,n));
    float fresnel=pow(sat(1.-abs(dot(n,eye))),3.);
    vec3 glint=vec3(.69,.85,.996)*(.42*gloss+.49*fresnel);
    vec3 weave=vec3(.059,.086,.123);
    float fiber=sin(st.x*.68+st.y*.69)*cos(st.x*.44-st.y*.49);
    vec3 c=weave*crisp+glint+vec3(.021)*fiber;
    if(kind==2)c=vec3(.945,.965,.975)*crisp+.23*glint;
    if(kind==3)c=mix(vec3(.04,.31,.8),vec3(.19,.8,1.),crisp)+.48*glint;
    if(kind==4){
        float p=st.y/37.+st.x/6.2831853;
        float dp=min(.24,.43*fwidth(p));
        float crease=1.-smoothstep(.014-dp,.071+dp,abs(fract(p)-.14));
        float ridges=sin(p*273.)*cos(st.y*1.38);
        ridges*=1.-smoothstep(.6,3.14,fwidth(p)*273.+fwidth(st.y)*1.38);
        float side=abs(cos(st.x));
        c=vec3(.077,.09,.116)*crisp+glint*.135+vec3(.015)*ridges;
        c*=1.-.62*crease;
        c=mix(c,vec3(.92,.958,.984)*crisp,smoothstep(.823,.89,side));
    }
    if(kind>=5){
        float shadow=1.-smoothstep(-.17,.54,lit);
        float depth=smoothstep(-34.,0.,localPos.z);
        vec3 base=kind==5?vec3(.053,.081,.135):vec3(.11,.164,.2);
        c=base*(.81+.35*depth)+glint*.59+vec3(.19,.24,.31)*smoothstep(.68,.99,lit);
        c*=.93-.29*shadow;
    }
    vec2 b=(screenPos-orb.xy)/max(.1,orb.z);
    float contact=length(b-vec2(.14,.22));
    c*=1.-(.22+.39*strain)*(1.-smoothstep(.73,1.22,contact));
    c+=vec3(.081,.091,.005)*(1.-smoothstep(.72,1.20,length(b)))*strain;
    outColor=vec4(clamp(c,.0,1.),1.);
}
