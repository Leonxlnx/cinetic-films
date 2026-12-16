// Intersection of the image plane with the vector text texture at a measured size.
uniform sampler2D literary;
uniform sampler2D specs;
vec4 limits(int id){return texelFetch(specs,ivec2(id,0),0);}
float captionD(vec2 pt,int id){
    vec2 span=vec2(704.,114.);
    vec2 uv=pt+span+vec2(.0,float(id)*228.);
    float d=unpackD(textureLod(literary,uv/vec2(1408.,2280.),0.).rg)*32.;
    float cut=sdBox(pt,span-vec2(2.));
    return max(d,cut);
}
float caption(vec2 pt,int id,float focus){
    vec4 extent=limits(id);
    float aa=.774*1080./size.y+focus;
    if(any(greaterThan(abs(pt),extent.xy+vec2(2.+aa))))return .0;
    return cover(captionD(pt,id),aa);
}
float trueType(vec2 pt,int id,float scale,float spread){
    return caption(pt/scale,id,(spread+.774*1080./size.y*(1.-scale))/max(.05,scale));
}
