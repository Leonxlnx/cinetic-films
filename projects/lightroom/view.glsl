uniform mat3 camRot;
uniform vec3 camAim;
uniform vec2 camLens;
const float focal=4.36111111;
vec3 cameraPoint(vec3 world){
    return camRot*(world-camAim)+vec3(0.,0.,camLens.x);
}
vec4 project(vec3 p){
    vec3 cam=cameraPoint(p);
    return vec4(camLens.y*vec2(2.,3.55555556)*cam.xy,cam.z*1.01-.12,cam.z);
}
vec3 world(vec2 uv,float d){return vec3((uv-.5)*vec2(1.,.6666667)/focal,1.)*d;}
vec2 film(vec4 clip){return clip.xy*.5/clip.w+.5;}
vec2 photo(vec2 uv){return vec2(uv.x,(uv.y-.5)*.84375+.5);}
