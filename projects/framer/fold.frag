#version 430
in vec2 uv;
in vec3 where,crease;
uniform sampler2DArray pages;
uniform sampler2D pulp,stone;
uniform float clock;
out vec4 color;
void main(){
    float t=clock-15.675;
    float a=crease.x;
    float v=crease.y;
    float index=crease.z;
    float tight=abs(sin(a));
    float shelter=(mod(index,2.)<.5?v:1.-v);
    vec3 N=normalize(cross(dFdy(where),dFdx(where)));
    vec3 V=normalize(vec3(0.,0.,2420.)-where);
    vec3 lamp=normalize(vec3(-.21,-.74,1.0));
    float soft=max(.0,dot(N,lamp));
    float specular=pow(max(0.,dot(N,normalize(lamp+.93*V))),19.);
    float depth=exp(-shelter*5.7);
    float top=exp(-(1.-shelter)*34.);
    vec4 fibres=texture(pulp,uv*vec2(2.24,1.25))-.5;
    vec3 face=texture(pages,vec3(uv,2.)).rgb;
    vec3 solid=face*(.45+.73*soft-.22*tight)*(1.-tight*depth*.52);
    solid+=vec3(.143,.136,.167)*(specular*.74+tight*top);
    solid+=vec3(.058,.041,.026)*(fibres.r+.38*fibres.b);
    solid+=vec3(.157,.032,.011)*tight*shelter;
    vec4 finish=texture(stone,uv*vec2(1.7,1.03))-.5;
    vec3 plate=face*(.34+.67*cos(-.19))+(.058*finish.b+.025*finish.g);
    vec3 shade=mix(solid,plate,smoothstep(.64,1.08,t));
    vec3 line=mix(vec3(1.),vec3(.975,.203,.033),smoothstep(.006,.057,t));
    color=vec4(mix(line,shade,smoothstep(.029,.213,t)),1.);
}
