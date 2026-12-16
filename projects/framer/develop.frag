#version 430
in vec2 uv;
uniform sampler2D image;
uniform float seed;
out vec4 color;
float grit(vec2 p){
    vec3 p3=fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    p3+=dot(p3,p3.yzx+33.33);
    return fract((p3.x+p3.y)*p3.z)-.5;
}
void main(){
    vec3 img=pow(max(texture(image,vec2(uv.x,1.-uv.y)).rgb,vec3(0.)),vec3(1./1.72));
    float luma=dot(img,vec3(.27,.65,.08));
    float gritAmt=.007+.018*sin(3.14159265*min(luma,1.));
    float grit1=grit(gl_FragCoord.xy)+.37*grit(gl_FragCoord.yx+fract(seed*.0984)*658.);
    vec3 c=img+gritAmt*grit1;
    color=vec4(c,1.);
}
