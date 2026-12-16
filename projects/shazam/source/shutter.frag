in vec3 world;
in vec3 normal;
in vec3 flatN;
in vec2 st;
in vec2 faceUV;
in float lip;
in float roll;
flat in int surface;
uniform sampler2DArray ink;
uniform sampler2D imageA;
uniform sampler2D nextA;
uniform sampler2D imageB;
uniform sampler2D nextB;
uniform sampler2D imageC;
uniform sampler2D nextC;
uniform float volume;
uniform float progress;
uniform vec3 portion;
uniform int phase;
out vec4 color;
vec3 plate(vec2 uv,int s){
    uv=clamp(uv,.002,.998);
    if(s==0)return mix(texture(imageA,uv).rgb,texture(nextA,uv).rgb,portion.x);
    if(s==1)return mix(texture(imageB,uv).rgb,texture(nextB,uv).rgb,portion.y);
    return mix(texture(imageC,uv).rgb,texture(nextC,uv).rgb,portion.z);
}
vec3 picture(int face,vec2 uv,float word){
    vec2 point=(uv-.5)*vec2(.913,.821)+vec2(.50,.422);
    vec3 footage=plate(point,face);
    float luma=sat(lum(footage));
    vec3 paper=vec3(1.84,1.72,1.37);
    vec3 x;
    if(face==0){
        float f=smoothstep(.22,.96,luma);
        x=mix(vec3(.002,.006,.034),vec3(.014,.093,.88),f);
        x+=sq(f)*vec3(.002,.142,.25);
        vec3 highlight=paper*(1.+sq(luma)*.49);
        x=mix(x,highlight,word);
    }else if(face==1){
        float f=smoothstep(.14,.80,luma);
        x=mix(vec3(.42,.114,.044),vec3(1.81,1.32,.93),f);
        x+=sq(f)*vec3(.19,.24,.25);
        vec3 hot=mix(vec3(.81,.021,.015),vec3(1.65,.037,.006),f);
        x=mix(x,hot,word);
    }else{
        vec3 photo=pow(footage,vec3(2.17))*vec3(2.29,.95,.73)+vec3(.008,.002,.013);
        float blue=smoothstep(4.44,6.12,progress);
        float line=uv.y+.147*uv.x+
          .046*sin(uv.x*9.31-progress*3.2)+.051*sin(uv.x*4.52+progress*3.8);
        float edge=(1.-smoothstep(.0,.017,abs(line-mix(1.18,-.29,blue))));
        float lifted=smoothstep(line-.021,line+.021,mix(1.18,-.29,blue));
        float path=1.-smoothstep(.59,.82,abs(uv.y-.515)*1.78);
        vec3 color=photo*mix((1.+1.45*max(.0,uv.y-.57)),.541,path*(1.-lifted));
        x=mix(color,vec3(1.8,1.6,1.17),mix(word,1.-word,lifted));
        x+=vec3(.97,.23,.09)*edge;
    }
    return x;
}
void main(){
    vec3 r=norm(world-eye);
    vec3 N=norm(normal);
    float side=sat(-dot(N,r));
    if(dot(flatN,r)>.0)discard;
    vec3 R=reflect(r,N);
    float angle=1.-abs(norm(flatN).z);
    float polish=sat(volume*2.+angle*1.9);
    float edge=lip*polish;
    vec2 uv=st;
    vec2 image=uv;
    float v=progress;
    vec2 coord=uv-.5;
    float factor=1.;
    if(surface==0){
        factor=1.+.037*exp(-sq((v-.12)/.65));
        coord.x-=.004*exp(-sq((v-.10)/.48));
    }else if(surface==1){
        factor=1.01+.041*smoothstep(2.26,3.54,v);
        coord.y+=.047*sin(coord.x*3.47);
        coord.x+=.018*smoothstep(2.68,3.84,v);
    }else{
        factor=.91+.115*smoothstep(4.56,6.19,v);
        coord.y+=.021;
    }
    coord=coord/factor+.5;
    vec2 micro=texture(fields,st*4.21).rg-.5;
    float air=angle*.041+.026*edge;
    vec2 offset=vec2(flatN.x*.023,flatN.y*.037)+vec2(sign(faceUV.x-.5)*edge*.024,0.);
    offset+=micro*air*.068;
    image=(image-.5)*.922+.5;
    float index=float(surface+phase*3);
    vec2 sliver=vec2(air*.14,air*.031);
    float word=texture(ink,vec3(coord+offset,index)).r;
    vec3 c=picture(surface,image+offset,word);
    if(air>.0009){
        float r=texture(ink,vec3(coord+offset+sliver,index)).r;
        float b=texture(ink,vec3(coord+offset-sliver,index)).r;
        c.r=picture(surface,image+offset+sliver,r).r;
        c.b=picture(surface,image+offset-sliver,b).b;
    }
    // The polish is thin over the photograph and thick at the bevel.
    float coat=pow(1.-side,2.4);
    float gloss=sat(volume*.78+angle*.9+edge*.66);
    vec3 studio=bath(R,2.9);
    vec3 spec=mix(studio,vec3(.24,.42,1.2),.42);
    float streak=exp(-sq((R.x*.26+R.z*.64-R.y*.45-.34)*17.));
    float pool=exp(-sq((R.z-.78)*22.));
    float edgeLight=exp(-sq((R.y-.30)*17.));
    studio+=vec3(.82,1.,1.16)*streak+vec3(1.96,1.1,.83)*pool;
    studio+=vec3(.64,.83,1.09)*edgeLight;
    c*=1.-gloss*sat(.28*angle+.48*edge);
    c=mix(c,studio,gloss*(.13+.48*coat+.29*edge));
    c+=spec*coat*.49*polish+(.12+edgeLight)*gloss*edge;
    color=vec4(c,1.);
}
