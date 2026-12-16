flat in vec4 paintCell;
flat in vec4 detail;
flat in vec4 optics;
void main(){
    float w=detail.x;
    float blur=detail.y;
    float aa=.84*(1080./size.y)*detail.w;
    float tol=sqrt(aa*aa+blur*blur);
    float dist=rr(st,vec2(w),w*detail.z);
    float height=(1.61+.102*w)*optics.z;
    float d2=rr(st-vec2(.0,height),vec2(w),w*detail.z);
    float edge=cover(dist,tol);
    float shadow=cover(d2,tol);
    float defocus=w/(w+.245*blur);
    float bevel=airy(dist+1.12,1.16+.2*blur)*optics.z;
    float exposure=.5-.39*clamp(st.y/w,-1.,1.);
    vec3 ink=paintCell.rgb;
    vec3 c=ink+bevel*(exposure-.48)*.268+.069*optics.x;
    vec3 dark=ink*.41+vec3(.073,.057,.092);
    vec4 layer=vec4(c,1.)*edge+vec4(dark,1.)*(1.-edge)*shadow*.78;
    float glint=airy(dist,1.6)*optics.x*exposure;
    fragColor=layer*paintCell.a*defocus;
    fragColor.rgb+=glint*.077*paintCell.a;
}
