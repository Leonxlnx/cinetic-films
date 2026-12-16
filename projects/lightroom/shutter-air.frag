#version 430
in vec2 uv;
out vec4 color;
uniform sampler2D summit;
uniform vec2 sourceAt;
uniform float alpha,light,negative,wide,roll,edge,clock,veil;
void main(){
    float c=cos(roll),s=sin(roll);
    vec2 p=uv-.5;
    p.y*=.5625;
    p=mat2(c,s,-s,c)*p;
    p*=vec2(1.,1.5)/wide;
    vec2 at=sourceAt+p;
    vec4 chip=texture(summit,at);
    vec3 col=pow(chip.rgb,vec3(2.26));
    float l=dot(col,vec3(.2126,.7152,.0722));
    float ice=smoothstep(.11,.62,l);
    vec3 shaded=col*mix(vec3(.48,.79,1.16),vec3(.97,1.034,1.04),ice);
    col=mix(col,shaded,veil);
    vec3 filtered=mix(vec3(.58,.86,1.42),vec3(1.41,1.36,1.23),sqrt(l));
    filtered=mix(filtered,vec3(.082,.29,1.1),chip.a*.29*(1.-l));
    col=mix(col,filtered,light);
    col=mix(col,pow(max(vec3(.03),vec3(.77,.94,1.25)-chip.rgb*.81),vec3(1.65)),negative);
    vec2 peak=(vec2(.575,.119)-sourceAt)*vec2(1.,.6666667)*wide;
    vec2 summitAt=.5+mat2(c,-s,s,c)*peak*vec2(1.,1.7778);
    vec2 apparent=summitAt+vec2(-.076-.084*cos(clock*8.81),-.057);
    vec2 flare=(uv-apparent)*vec2(1.,.5625);
    float h=length(flare);
    col+=edge*(vec3(.52,.63,1.)*exp(-h*9.)+vec3(1.04,.71,.3)*exp(-h*39.))*1.21;
    color=vec4(col,alpha);
}
