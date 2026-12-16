uniform vec3 shade_origin,hAxis,vAxis,sunshine;
uniform float shade_scale,castGlyphs;
uniform sampler2D shadeMap;
float occluded(vec3 spot){
    if(castGlyphs<.5)return 0.;
    vec3 d=spot-shade_origin;
    vec2 uv=vec2(dot(d,hAxis),dot(d,vAxis))*.5/shade_scale+.5;
    float test=.5-dot(d,sunshine)*.12-.0019;
    if(any(greaterThan(abs(uv-.5),vec2(.495))))return 0.;
    vec2 pix=uv*1024.-.5;vec2 w=fract(pix);
    vec2 low=floor(pix);
    vec2 hits=vec2(0.);
    for(int j=0;j<2;++j){
       float a=step(texelFetch(shadeMap,ivec2(low)+ivec2(0,j),0).r,test);
       float b=step(texelFetch(shadeMap,ivec2(low)+ivec2(1,j),0).r,test);
       hits[j]=mix(a,b,w.x);
    }
    return mix(hits.x,hits.y,w.y);
}
