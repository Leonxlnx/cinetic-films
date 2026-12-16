in vec3 where;
in vec3 normal;
in vec4 coord;
out vec4 outPixel;
void main(){
    vec3 n=normalize(normal);
    vec3 sunRay=normalize(vec3(sun()*.72,-1.));
    float l=sat(abs(dot(sunRay,n)));
    vec3 u=dFdx(where),v=dFdy(where);
    float area=sq(size.x*.1975)*length(cross(u,v));
    float pressure=l*area;
    float share=1.-.53*coord.w;
    float lum=min(9.,max(.0,pressure))*share;
    outPixel=vec4(lum,lum*(.21+.53*coord.x+.26*l),0.,1.);
}
