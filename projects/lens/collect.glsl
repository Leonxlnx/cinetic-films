in vec2 st;
out vec4 fragColor;
uniform sampler2D image;
uniform vec2 outputSize;
uniform vec3 film;
void main(){
 vec4 original=texture(image,st);
 float r=abs(original.a)*film.y;
 if(r<.55){fragColor=vec4(original.rgb,1.);return;}
 #ifdef FINE
 const int N=20;
 #else
 const int N=10;
 #endif
 vec2 o=vec2(1.,1.)/vec2(1920.,1080.);
 vec3 result=original.rgb;float total=1.;
 float angle=hash(floor(st*outputSize*.5))*6.2832;
 vec2 dir=vec2(cos(angle),sin(angle));
 float lod=clamp(log2(max(.01,r*outputSize.x/1920.)) - 1.99,0.,4.);
 for(int i=1;i<=N;i++){
    float u=sqrt((float(i)-.4)/float(N));
    vec2 p=st+dir*o*u*r;
    vec4 q=textureLod(image,p,lod);
    float w=clamp(1.56-.7*u+min(0.,original.a-q.a)*.08,.04,1.);
    result+=q.rgb*w;
    total+=w;
    dir=mat2(-.73737,.67549,-.67549,-.73737)*dir;
 }
 fragColor=vec4(result/total,1.);
}
