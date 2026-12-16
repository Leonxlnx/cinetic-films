"""Subpixel source resolve and final contrast limited to the local range."""
LINEAR="""
uniform sampler2D frame;
uniform float gain;
uniform vec2 taps;
out vec4 outPixel;
void main(){
    vec2 p=gl_FragCoord.xy/size;
    vec2 s=taps*.271;
    vec3 a=texture(frame,p+s).rgb+texture(frame,p-s).rgb
          +texture(frame,p+s*vec2(1.,-1.)).rgb+texture(frame,p+s*vec2(-1.,1.)).rgb;
    a=mix(.25*a,texture(frame,p).rgb,.18);
    outPixel=vec4(a*gain,1.);
}"""
GAMMA="""
uniform sampler2D frame;
out vec4 outPixel;
vec3 encode(vec3 color){return pow(max(color,vec3(.0)),vec3(1./2.2));}
void main(){
   vec2 p=gl_FragCoord.xy/size;
   vec2 d=1./size;
   vec3 c=encode(texture(frame,p).rgb);
   vec3 a=encode(texture(frame,p+vec2(d.x,0.)).rgb);
   vec3 b=encode(texture(frame,p-vec2(d.x,0.)).rgb);
   vec3 k=encode(texture(frame,p+vec2(0.,d.y)).rgb);
   vec3 l=encode(texture(frame,p-vec2(0.,d.y)).rgb);
   vec3 peak=max(max(a,b),max(k,l)), low=min(min(a,b),min(k,l));
   vec3 profile=4.*c-a-b-k-l;
   // Local luminance range caps outlines. No halo against solid white.
   vec3 candidate=c+.055*profile;
   c=clamp(candidate,min(low,c),max(peak,c));
   c+=.0032*(hash(gl_FragCoord.xy)-.5);
   outPixel=vec4(c,1.);
}"""
