in vec2 uv;
out vec4 color;
uniform sampler2DArray plate;
uniform float frame;
uniform float opacity;
void main(){
    float n=floor(frame);
    vec2 a=texture(plate,vec3(uv,n)).rg;
    vec2 b=texture(plate,vec3(uv,n+1.)).rg;
    vec2 t=mix(a,b,fract(frame));
    float k=t.g*opacity;
    vec3 runoff=textureLod(fields,uv*vec2(4.4,3.1)+sec*vec2(-.031,.15),0.).rgb;
    float lace=smoothstep(.22,.69,runoff.b*.72+runoff.g*.28);
    k*=mix(.72+.28*lace,.14+.72*lace*lace,warmth);
    if(k<.005)discard;
    vec3 c=mix(vec3(.28,.65,.85),vec3(.69,.61,.53),warmth);
    float sparkle=warmth*pow(sat(runoff.r*runoff.b*2.),7.)*1.66;
    color=vec4(c*(.125+t.r*t.r*1.12+sparkle),min(k,.79));
}
