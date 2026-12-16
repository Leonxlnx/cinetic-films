#version 330
uniform sampler2D live;
uniform sampler2DArray letters;
uniform sampler2DArray negative;
uniform float frame,nViews,plan,carry;
in vec2 pos;
in vec2 local;
flat in vec2 bounds;
flat in vec4 prog;
flat in vec4 ref;
flat in float strip;
out vec4 outColor;
#define TAU 6.28318530718
float sat(float v){return clamp(v,0.,1.);}
float gauss(float x){return exp(-x*x);}
float sbox(vec2 p,vec2 b,float r){
    vec2 q=abs(p)-(b-r);
    return length(max(q,0.))+min(max(q.x,q.y),0.)-r;
}
float noise(vec2 p){
    vec3 n=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
vec2 uv(vec2 p){return p/vec2(1920.,-1080.)+vec2(0.,1.);}
vec3 printing(vec2 p,float i){
    float idx=(nViews-1.)*i/11.;
    vec2 crop=uv(p);
    crop.x=(crop.x-.5)*(1920.*42.96)/(1080.*69.6)+.5;
    return texture(negative,vec3(crop,round(idx))).rgb;
}
void main(){
    float cut=prog.x, gather=prog.y, shape=prog.z, ink=prog.w;
    float cover=ref.z;
    float exit1=ref.w;
    float lineNoise=noise(gl_FragCoord.xy)-.5;
    float activeShade=cut*(1.-ink);
    float h=min(bounds.x,bounds.y);
    float roundness=mix(mix(.13,5.1,cut),min(5.,h*.91),ink);
    roundness=mix(roundness,2.569,smoothstep(.72,.99,exit1));
    float d=sbox(local,bounds,roundness);
    float glyph=(texture(letters,vec3(local/104.+.5,strip)).r*255.-128.)/5.;
    float textDistance=mix(d,glyph,shape);
    float w=max(.51,.647*fwidth(textDistance));
    float edge=1.-smoothstep(-w,w,textDistance);
    if(frame<426.&&strip<12.)edge=step(textDistance,.0);
    if(cover<.002||edge<.001)discard;
    float x=local.x/max(.1,bounds.x);
    float arc=sin(.5*TAU*(.5*x+.5));
    float t=frame*.027;
    float att=gauss((x+.48-.52*sin(.44*strip-t))*7.2);
    float shine=gauss((x+.78)*18.)+.31*gauss((x-.86)*28.);
    vec2 shift=vec2(18.5*(x*x*x-x),4.*arc)*cut*(1.-gather);
    vec3 liveColor=texture(live,uv(pos+shift)).rgb;
    float index=strip;
    if(plan>.5){
        float progress=smoothstep(425.,471.,frame);
        index=floor(strip*progress+.5);
    }
    float z=round(index*(nViews-1.)/11.)/(nViews-1.);
    float face=1024.+z*238.;
    float rise=711.-388.*smoothstep(.14,.875,z);
    // The global horizontal coordinate stays monotone across every optical
    // boundary. A beak or eye can cross a division without appearing twice.
    float count=strip+.5+.5*x;
    float q=smoothstep(382.,443.,frame);
    float registration=smoothstep(447.,483.,frame);
    float mapX=mix((count-7.5)*160.,24.*count-349.,registration)+shift.x;
    float focal=461.+246.*q;
    float mapY=mix(rise+pos.y-focal,ref.y+local.y*.89,smoothstep(.14,.964,gather))+shift.y;
    vec3 pic=printing(vec2(face+mapX,mapY),index);
    vec3 c=mix(liveColor,pic,smoothstep(.35,.91,cut));
    float vf=1.-smoothstep(.85,1.,abs(x));
    c*=1.-.104*activeShade*(1.-vf);
    c+=vec3(.071,.088,.123)*(shine+att*.51)*activeShade;
    c+=vec3(.042,.072,.097)*activeShade*gauss((d+2.)*1.6);
    float shadow=gauss((d+1.)*.67);
    c*=1.-.17*shadow*activeShade;
    float sheen=gauss((pos.x-(frame-525.)*19.-605.)/73.)*(1.-exit1);
    vec3 blue=vec3(.048,.107,.316);
    vec3 selected=vec3(.97,.291,.037);
    if(strip>11.5)blue=selected;
    else if(strip<.5)blue=mix(blue,selected,mix(smoothstep(.51,.965,exit1),smoothstep(611.,616.,frame),carry));
    float fiber=(noise(pos*vec2(.23,1.04))-.5)*.022;
    c=mix(c,blue+sheen*vec3(.036,.079,.186)+fiber,ink);
    outColor=vec4(clamp(c+lineNoise*.006,0.,1.),edge*cover);
}
