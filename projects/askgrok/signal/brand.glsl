uniform sampler2D icons;
uniform sampler2D pigment;
vec2 branding(vec2 r,int id){
    vec2 offset=vec2(float(id%4),float(id/4));
    vec4 shape=textureLod(icons,(offset+.5+clamp(r*.753,-.49,.49))/4.,0.);
    return vec2(.5*unpackD(shape.rg),.2*unpackD(shape.ba));
}
vec3 brandPrint(vec3 col,vec2 pos,int id,float w,float alpha,float softness){
    if(alpha<.001||max(abs(pos.x),abs(pos.y))>w*.632||w<.001)return col;
    vec2 d=branding(pos/w,id)*w;
    vec3 fill=texelFetch(pigment,ivec2(id,0),0).rgb;
    float aa=.801*1080./size.y+softness;
    vec3 ink=mix(fill,one,cover(d.y,aa));
    return mix(col,ink,alpha*cover(d.x,aa));
}
