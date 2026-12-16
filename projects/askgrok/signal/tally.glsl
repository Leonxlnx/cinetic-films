uniform sampler2D audience;
uniform sampler2D result;
uniform sampler2D b2;
uniform sampler2D b4;
uniform sampler2D b8;
uniform sampler2D b16;
uniform sampler2D b32;
float registerLines(vec2 p,float baseline,float halfheight,float aa){
    float d=unpackD(textureLod(result,(p+vec2(448.,baseline))/vec2(896.,332.),.0).rg)*24.;
    float ink=ss(aa,-aa,d);
    return ink*cover(sdBox(p,vec2(430.,halfheight)),1.);
}
vec3 status(vec3 col,vec2 p,float f){
    float aa=.8*1080./size.y;
    float t=f-.014*p.x;
    float q=ss(741.,753.,t);
    float finish=ss(793.,801.,t);
    float gate=q*(1.-finish);
    vec2 start=p+vec2(.0,58.*finish-31.*(1.-q));
    float art=registerLines(start/(1.+.079*(1.-q)-.093*finish),70.,58.,aa+8.*(1.-gate));
    float focus=ss(-256.,187.,p.x);
    vec3 ink=mix(vec3(.372,.131,.813),vec3(.058,.041,.108),ss(-286.,-204.,p.x));
    col=mix(col,ink,art*gate);
    // The total enters a different plane vacated by the outgoing text.
    float tm=f-p.x*.014;
    float a=ss(799.,816.,tm);
    float exit0=ss(863.,884.,f-p.x*.012);
    float settle=ss(795.,830.,f);
    float y=mix(-4.,-78.,ss(798.,867.,f))-79.*exit0;
    float x=150.*sq(1.-a);
    vec2 total=p-vec2(.0,y+68.*(1.-a)+.15*x);
    total.x-=x;
    float mag=mix(.83,1.,settle)+.041*ss(827.,873.,f)-.12*exit0;
    float mask=registerLines(total/mag,225.,85.,aa+12.*(1.-a)+9.*exit0);
    float shine=bell(p.x-mix(-392.,539.,curve(814.,859.,f,1.98)),98.);
    vec3 colour=vec3(.976,.99,1.)-.224*vec3(1.,.15,.012)*bell(p.y+22.,49.)*shine;
    return mix(col,colour,mask*a*(1.-exit0));
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    vec3 col=textureLod(audience,st,0.).rgb;
    vec3 mist=textureLod(b8,st,.0).rgb*.26+textureLod(b16,st,.0).rgb*.31+textureLod(b32,st,.0).rgb*.43;
    vec3 halo=textureLod(b2,st,.0).rgb*.62+textureLod(b4,st,.0).rgb*.38;
    float dark=ss(793.,828.,f);
    col+=dark*(max(.0*one,halo-mist*.49-.13)*.38+max(.0*one,mist-.22)*.46);
    col=status(col,p,f);
    col+=.009*(grain(gl_FragCoord.xy+f*.104)-.5);
    fragColor=vec4(col,1.);
}
