#version 430
in vec3 dye;in float textureMix;
out vec4 color;
void main(){
    vec2 uv=gl_PointCoord-.5;
    float power=dot(uv,uv);
    float edge=max(0.,1.-4.*power);
    float body=mix(edge*edge,exp(-power*11.2),textureMix);
    color=vec4(dye*body,1.);
}
