in vec2 q;
out vec4 color;
void main(){
    vec3 r=gaze();
    vec2 p=eye.xy-r.xy*(eye.z/min(-.0001,r.z));
    float d=screenDistance(p);
    float width=max(.00001,.84*max(length(dFdx(p)),length(dFdy(p))));
    vec3 R=reflect(r,vec3(.0,.0,1.));
    vec3 behind=mix(vec3(.006,.016,.067),vec3(.143,.069,.069),sat(.448+.093*p.x));
    behind+=glass(R)*.218;
    vec3 c=rail(behind,p,r,d,width);
    if(d<.176+width){
        vec3 body=rim(p,max(.0,d),r);
        vec3 ui=button(p,r,width);
        float kick=exp(-sq((progress-61.309)*5.17));
        ui+=glass(R)*(.00129+.049*kick+.113*pow(1.-abs(r.z),3.))*marks.x;
        ui=mix(ui,body,safe(-d,width));
        c=mix(c,ui,safe(d-.176,width));
    }
    c=bead(c,p,r,width);
    color=vec4(c,1.);
}
