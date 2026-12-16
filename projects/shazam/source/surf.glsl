uniform sampler2DArray letters;
uniform sampler2D film1;
uniform sampler2D film1b;
uniform sampler2D film2;
uniform sampler2D film2b;
uniform sampler2D film3;
uniform sampler2D film3b;
uniform vec3 portion;
vec3 filmWave(vec2 uv){
    uv=clamp(uv,vec2(.009),vec2(.991));
    return mix(texture(film1,uv).rgb,texture(film1b,uv).rgb,portion.x);
}
vec3 silkWave(vec2 uv){
    uv=clamp(uv,vec2(.129,.021),vec2(.871,.99));
    return mix(texture(film2,uv).rgb,texture(film2b,uv).rgb,portion.y);
}
vec3 filmSun(vec2 uv){
    uv=clamp(uv,vec2(.003),vec2(.997));
    return mix(texture(film3,uv).rgb,texture(film3b,uv).rgb,portion.z);
}
vec3 sunrise(vec3 ray){
    vec2 uv=vec2(atan(-ray.z,-ray.x),asin(clamp(ray.y,-.999,.999)));
    uv=uv*vec2(.393,-.704)+vec2(.673,.446);
    vec3 image=filmSun(uv);
    vec3 photo=pow(image,vec3(2.07))*vec3(2.4,1.19,.66)+vec3(.014,.004,.021);
    vec3 air=heavens(ray,3.8)*vec3(.841,.429,.38);
    float field=smoothstep(.011,.48,-ray.x);
    vec3 sky=mix(air,photo,field);
    return sky;
}
