// Smoothly retain the rolled highlights in warm, reflective ink.
// The first two derivatives agree with the unmodified surface at entry.
// This applies to exposed material. It never grades terminal or brand ink.
uniform vec3 uShoulder;
vec3 reflectance(vec3 ink){
    if(uShoulder.y<=uShoulder.x)return ink;
    float width=uShoulder.y-uShoulder.x;
    vec3 excess=max(ink-uShoulder.x,vec3(.0));
    vec3 slope=excess/width;
    vec3 picture=ink-excess+excess*inversesqrt(1.+slope*slope);
    float drop=max(.0,min(1.,ink.r)-picture.r);
    vec2 gap=max(uShoulder.y-picture.gb,.0);
    vec2 fill=drop*vec2(uShoulder.z,.61*uShoulder.z);
    picture.gb+=fill*gap/(gap+fill+.00001);
    return picture;
}
