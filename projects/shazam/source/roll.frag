in vec2 q;
out vec4 color;
void main(){
    vec3 r=gaze();
    vec3 view=sunrise(r);
    float voidLight=chorus.z;
    if(voidLight<.999){
        vec2 p=eye.xy-r.xy*(eye.z/min(-.0001,r.z));
        float d=screenDistance(p);
        float width=max(.00001,.84*max(length(dFdx(p)),length(dFdy(p))));
        vec3 R=reflect(r,vec3(.0,.0,1.));
        vec3 behind=mix(vec3(.006,.016,.067),vec3(.143,.069,.069),sat(.448+.093*p.x));
        behind+=glass(R)*.218;
        vec3 c=rail(behind,p,r,d,width);
        if(d<.176+width){
            vec3 body=rim(p,max(.0,d),r);
            vec3 ui=vec3(.08,.013,.024);
            ui=mix(ui,body,safe(-d,width));
            c=mix(c,ui,safe(d-.176,width));
        }
        view=mix(c,view,voidLight);
    }
    color=vec4(view,1.);
}
