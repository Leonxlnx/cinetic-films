#version 430
in vec2 uv;
in vec3 localPos;
in float face,open;
flat in int plate;
uniform sampler2D depth,photo;
uniform float time;
out vec4 color;
void main(){
    float z=texture(depth,uv).r;
    float sky=smoothstep(9.54,10.43,z);
    if(uv.y>1.){
        float tail=uv.y-1.;
        float shore=uv.x<.6?.66:-.45;
        vec2 shift=vec2(shore*tail,-tail-.31*tail*tail);
        float pass=texture(depth,uv+shift).x;
        sky=smoothstep(9.54,10.43,pass)*(1.-smoothstep(.32,.54,tail));
    }
    if(sky<.003)discard;
    vec3 c=texture(photo,uv).rgb;
    float contour=clamp(54.*length(vec2(dFdx(sky),dFdy(sky))),.0,1.);
    float j=float(plate);
    vec3 base=plate==2?vec3(.86,.939,1.031):(plate==1?vec3(.011,.214,.74):vec3(.046,.029,.246));
    vec3 refract=mix(c.bgr,c.rgb,.2)*vec3(.28,.61,.89);
    float wet=sin(3.14159265359*open);
    float ray=localPos.y*.76-localPos.x*.081+face*.12;
    float r=ray-.61+1.28*open;
    float specular=exp(-abs(r)*91.);
    float vein=exp(-abs(r-.03)*17.);
    float inside=clamp((z-9.61)/2.39,.0,1.);
    vec3 colorant=mix(base,base*.57+refract*.39,wet*.94);
    colorant*=mix(1.,.49+.86*face,wet);
    colorant+=wet*specular*vec3(1.37,.91,.54);
    colorant+=wet*vein*vec3(.028,.32,.61);
    colorant+=wet*vec3(.084,.43,.96)*(1.-inside);
    colorant+=contour*wet*vec3(.29,.72,1.25);
    colorant+=wet*exp(-abs((ray+.61-1.11*open)*46.))*vec3(.15,.43,.98);
    color=vec4(colorant,sky);
}
