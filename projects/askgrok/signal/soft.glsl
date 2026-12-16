uniform sampler2D src;
uniform float spread;
void main(){
    vec2 o=.542*spread/size;
    vec2 v=vec2(o.x,-o.y);
    vec4 avg=texture(src,st)*4.;
    avg+=texture(src,st+o);
    avg+=texture(src,st-o);
    avg+=texture(src,st+v);
    avg+=texture(src,st-v);
    avg+=1.38*(texture(src,st+vec2(1,0)*o)+texture(src,st-vec2(1,0)*o)+texture(src,st+vec2(0,1)*o)+texture(src,st-vec2(0,1)*o));
    fragColor=avg/13.52;
}
