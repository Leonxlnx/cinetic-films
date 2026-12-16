#version 430
uniform sampler2D mirror;
uniform vec3 eye;
uniform vec2 viewport;
uniform float water,extent,now,pulse,bass,hue,power,rig,mirrorheight,blocks;
uniform mat4 backProject;
uniform int mode;
in vec3 local,N;
in vec4 projected;
in float relief;
out vec4 outColor;
float sat(float v){return clamp(v,0.,1.);}
float sq(float v){return v*v;}
#include "wet.glsl"
void main(){
    vec3 n=normalize(N);
    vec3 v=normalize(eye-local);
    vec3 r=normalize(reflect(-v,n));
    float f=.031+.969*pow(1.-sat(dot(v,n)),5.);
    vec3 sky=wet(r,rig,now);
    vec3 gold=vec3(1.,.30,.068)*dot(sky,vec3(.22,.67,.11))*1.27;
    sky=mix(gold,sky,hue);
    // Project the specular ray through the actual second camera. Intersect
    // at product height. With a flat surface the two silhouettes line up.
    vec3 hit=local+r*(water+mirrorheight-local.y)/max(.001,r.y);
    vec4 projectedHit=backProject*vec4(hit,1.);
    vec2 uv=projectedHit.xy/max(.05,projectedHit.w)*.5+.5;
    float bokeh=clamp(.83+log2(1.+length(fwidth(uv))*121.),.8,3.95);
    vec4 reflected=textureLod(mirror,uv,bokeh);
    float edge=smoothstep(.0,.06,min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y)));
    edge*=smoothstep(.035,.19,r.y)*smoothstep(.03,1.,projectedHit.w);
    if(mode==4)edge*=.16+.84*smoothstep(1.43,2.19,now);
    vec3 reflectedProduct=reflected.rgb/max(.016,reflected.a)*vec3(.78,.89,1.);
    sky=mix(sky,reflectedProduct*3.48,sat(reflected.a)*edge);
    if(blocks>.0){
        vec2 district=(local.xz+vec2(.0,-2.46)+n.xz*.84)/vec2(.417,.386);
        vec2 edge2=abs(fract(district)-.5);
        float a=max(edge2.x,edge2.y);
        vec3 blue=mix(vec3(.067,.26,.85),vec3(.11,.82,.92),.5+.5*cos(district.y*.19));
        sky+=blue*blocks*(.58+.46*cos(2.1*district.x+now))*(1.-smoothstep(.16,.42,a));
    }
    float back=1.-smoothstep(.56,1.,max(abs(local.x),abs(local.z))/extent);
    vec3 body=vec3(.0009,.006,.014)*max(.12,.61+relief)*(1.8-.8*wetContrast);
    vec3 col=(sky*f+body)*power*(.83+.24*pulse);
    if(mode==4&&now>.0&&now<1.46){
        float radial=4.34*now-length(local.xz);
        float wave=max(smoothstep(-1.29,.88,radial),smoothstep(.95,1.24,now))*smoothstep(.0,.24,now);
        float rim=exp(-sq((wave-.45)*5.));
        col+=vec3(.067,.277,.71)*rim*.61;
    }
    vec3 image=col*back+vec3(.00035,.00068,.0018);
    if(mode==4&&now>4.8){
        vec2 q=(gl_FragCoord.xy/viewport-.5)*vec2(1.7778,1.);
        float beat=44.32+now*1.95;
        float intensity=.27+.38*smoothstep(46.,55.,beat);
        vec3 toner=mix(vec3(.015,.016,.018),vec3(.0005,.007,.046),.95);
        vec3 studio=toner*exp(-dot(q,q)*4.5-abs(q.y-.09)*1.1)*intensity+vec3(.0006,.00072,.00092);
        image+=smoothstep(53.93,55.88,beat)*(studio-vec3(.00035,.00068,.0018));
    }
    outColor=vec4(clamp(image,vec3(0.),vec3(14.)),max(.01,projected.w));
}
