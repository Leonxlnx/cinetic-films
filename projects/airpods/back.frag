#version 430
in vec2 uv;
uniform float mode,strength,now;
out vec4 outColor;
void main(){
    vec2 q=(uv-.5)*vec2(1.7778,1);
    vec3 toner=mix(vec3(.015,.016,.018),vec3(.0005,.007,.046),max(mode,0.));
    toner=mix(toner,vec3(.034,.009,.002),max(-mode,0.));
    vec3 col=toner*exp(-dot(q,q)*4.5-abs(q.y-.09)*1.1)+vec3(.0006,.00072,.00092);
    outColor=vec4(col*strength,1);
}
