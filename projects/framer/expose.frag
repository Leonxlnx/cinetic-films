#version 430
in vec2 uv;
uniform sampler2D image,terrainDepth,stone;
uniform sampler2DArray pages;
uniform float time,weight;
out vec4 color;
float ease(float x){x=clamp(x,0.,1.);return x*x*(3.-2.*x);}
float stepper(float a,float b,float x){return ease((x-a)/(b-a));}
vec2 lettering(vec2 q){
    float inside=step(0.,q.x)*step(q.x,1.)*step(0.,q.y)*step(q.y,1.);
    return texture(pages,vec3(clamp(q,.0,1.),5.)).rg*inside;
}
void main(){
    vec2 q=uv;
    vec3 plate=texture(image,vec2(q.x,1.-q.y)).rgb;
    float t=time;
    vec3 light=vec3(1.,.945,.794);
    vec3 red=vec3(.984,.182,.025);
    if(t>5.214){
        float top=stepper(5.196,5.89,t);
        float bottom=stepper(5.75,6.20,t);
        float s=1.+.16*(1.-top)-.006*(t-5.8);
        vec2 st=(q-.5)/s+.5;
        float inAir=1.-stepper(5.625,5.942,t);
        vec2 ortho=st+vec2(.895*(1.-top),0.);
        float d=ortho.x-.52;
        vec2 typeUV=ortho+inAir*vec2(.21*d*d,-.164*d+.31*d*(ortho.y-.24));
        float a=lettering(typeUV).r;
        float zSample=texture(terrainDepth,vec2(q.x,1.-q.y)).r;
        float rayLength=.024*65./(65.-zSample*(65.-.024));
        float behind=stepper(.67,.692,rayLength+.24*(q.x-.55));
        // The word is on the interior wall. Wait until the exterior face of
        // the A has cleared the left edge before its first letter can show.
        a*=mix(1.,behind,inAir)*stepper(5.506,5.538,t);
        float b=lettering(st-vec2(.785*(1.-bottom),0.)).g;
        float z=a+b;
        float w=stepper(-.06,.08,q.x+.18*q.y-1.48+stepper(5.83,6.22,t)*1.76);
        vec3 photo=texture(pages,vec3(.5+(q-.5)*(.98-.04*(t-5.5)),6.)).rgb;
        float flecks=texture(stone,typeUV*vec2(.83,.57)).g-.5;
        vec3 localLight=mix(light,vec3(.94,.679,.38)+plate*.32+flecks*.25,inAir);
        vec3 before=mix(plate,localLight,z);
        vec3 after=mix(light,photo,z);
        plate=mix(before,after,w);
        float u=stepper(-.03,.04,1.-q.y+.074*q.x-1.26+stepper(6.48,6.94,t)*1.38);
        plate=mix(plate,mix(red,light,z),u);
        if(t>7.){
            float flip=stepper(7.025,7.39,t);
            vec2 prev=q+vec2(0.,flip);
            float oldmask=dot(lettering(prev),vec2(1.));
            vec2 r=q+vec2(0.,flip-1.);
            vec3 story=texture(pages,vec3(clamp(r,0.,1.),3.)).rgb;
            plate=r.y<0.?mix(red,light,oldmask):story;
        }
    }
    color=vec4(pow(max(vec3(.0),plate),vec3(1.72))*weight,weight);
}
