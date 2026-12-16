in vec3 where;
out vec4 outPixel;
void main(){
    outPixel=vec4(.5+where.z*.4,1.,0.,1.);
}
