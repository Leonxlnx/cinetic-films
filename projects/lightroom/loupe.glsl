// The normal desktop is kept over its full extent. An oversampled insert
// handles the toolbar and the thin stroke of the active mask, even close up.
uniform vec4 window;
uniform sampler2D detail;
uniform int fine;
uniform float threshold;
vec3 artwork(sampler2D paper,vec2 at,float bias){
    vec3 original=texture(paper,at,bias).rgb;
    if(fine==0)return original;
    vec2 p=at*vec2(1200.,775.)-window.xy;
    vec2 t=p/window.zw;
    vec3 higher=texture(detail,t,bias).rgb;
    float visible=smoothstep(.0,7.,p.x)*(1.-smoothstep(window.w-7.,window.w,p.y));
    return mix(original,higher,visible);
}
vec3 instrumentWidth(vec3 delta,float pixels){
    float optical=threshold>1.?max(1.,pixels/threshold):1.;
    return max(fwidth(delta)*optical,vec3(.0015));
}
