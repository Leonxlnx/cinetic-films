#ifdef EMISSION
uniform sampler2D hdr;
void main(){
    vec3 col=max(texture(hdr,uv).rgb,vec3(0.));
    float level=lum(col);
    pixel=vec4(col*(.06+.23*progress(.12,1.3,level)+.71*progress(1.,7.,level)),1.);
}
#endif
#ifdef PRINT
uniform sampler2D hdr;
uniform sampler2D air;
uniform float bleed;
uniform float iso;
uniform float density;
uniform float grains;
vec3 soft(vec2 v,float level){
    float l=max(level+log2(size.x/1920.),0.);
    vec2 px=vec2(exp2(l+.35))/size;
    return .25*(textureLod(air,v+px,l).rgb+textureLod(air,v-px,l).rgb+
        textureLod(air,v+vec2(px.x,-px.y),l).rgb+textureLod(air,v+vec2(-px.x,px.y),l).rgb);
}
vec3 tone(vec3 x){
    x=max(vec3(0.),x);
    vec3 y=(x*(2.32*x+.118))/(x*(2.08*x+.67)+.177);
    y=min(y,vec3(1.));
    y=pow(y,vec3(.48));
    return y;
}
void main(){
    vec2 v=uv-.5;
    float d2=dot(v,v);
    vec2 fringe=v*d2*vec2(.00142,.00118);
    vec3 neg=vec3(texture(hdr,uv+fringe).r,texture(hdr,uv).g,texture(hdr,uv-fringe).b);
    vec3 a=soft(uv,2.4),b=soft(uv,3.98),c=soft(uv,5.6),d=soft(uv,7.15);
    vec3 bloom=.31*a+.29*b+.26*c+.14*d;
    vec3 light=neg+bloom*bleed;
    light+=vec3(1.,.31,.13)*(.049*bleed*lum(a+b));
    light*=iso*max(.16,1.-d2*density);
    vec3 exposed=tone(light);
    float signal=lum(exposed);
    float grain=random12(gl_FragCoord.xy+fract(time*vec2(13.71,1.9362))*16384.)-.5;
    grain+=.58*(random12(gl_FragCoord.xy+time)-.5);
    float amp=mix(.009,.042,sqrt(max(0.,signal*(1.-signal)))*2.);
    exposed+=grain*amp*grains;
    exposed+=vec3(.006,.009,.014)*(1.-sat(signal*2.));
    pixel=vec4(sat(exposed),1.);
}
#endif
#ifdef ACCUM
uniform sampler2D frame;
uniform float total;
void main(){pixel=texelFetch(frame,ivec2(gl_FragCoord.xy),0)*total;}
#endif

