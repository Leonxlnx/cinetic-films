uniform mat3 turn;
uniform vec3 aim;
uniform vec2 balance,extent;
vec4 project(vec3 p){
    vec3 cam=turn*(p-aim);
    float d=extent.x, z=extent.y;
    float w=(d-cam.z)/d;
    vec2 h=(cam.xy/vec2(960.,540.))*z+(balance*2.-1.)*w;
    return vec4(h,-cam.z/d*.42,w);
}
