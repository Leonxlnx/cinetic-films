uniform vec3 eyeOrigin;
uniform vec3 eyeRay;
uniform vec3 eyeRight;
uniform vec3 eyeDown;
uniform float eyeLens;
Eye cinema(vec2 v){
    return Eye(eyeOrigin,normalize(eyeRay*eyeLens+v.x*eyeRight+v.y*eyeDown));
}
