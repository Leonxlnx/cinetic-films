#version 430
noperspective in float curveY;
noperspective in vec3 hue;
noperspective in float stroke;
out vec4 color;
void main(){
    float a=1.-smoothstep(.136,1.,abs(curveY));
    color=vec4(hue*a*stroke,0.);
}
