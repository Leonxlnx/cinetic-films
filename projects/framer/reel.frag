#version 430
in vec2 uv;
in vec3 where,state;
uniform sampler2D ed,pulp;
uniform vec2 direction;
uniform float clock,radius;
out vec4 color;
float bell(float s){return exp(-s*s);}
void main(){
    float a=state.x;
    float h=state.y;
    float u=state.z;
    vec3 N=normalize(vec3(direction*sin(a),cos(a)));
    vec3 V=normalize(vec3(0.,0.,3.23)-where);
    vec3 face=texture(ed,uv).rgb;
    float shade=1.-smoothstep(.48,1.57,-u/radius);
    if(dot(V,N)>0.){
        float falloff=.91+.083*dot(N,normalize(vec3(-.25,-.64,1.)));
        vec3 result=face*mix(1.,falloff,shade);
        result*=mix(vec3(1.),vec3(.474,.24,.14),.87*shade);
        color=vec4(result,1.);
        return;
    }
    vec2 q=vec2(h,u);
    vec4 grain=texture(pulp,q*vec2(.65,3.8))-.5;
    vec4 wear=texture(pulp,q*vec2(1.47,7.6))-.5;
    N=normalize(-N+vec3(.053*grain.g,.027*wear.a,.024*grain.b));
    vec3 R=reflect(-V,N);
    float x=dot(R.xy,direction);
    float across=dot(R.xy,vec2(-direction.y,direction.x));
    float lobe=x-.311*R.z-.148*h-.078*sin(clock*5.);
    float glint=.72*bell((lobe-.672)*4.7)+.21*bell((lobe-.508)*31.);
    glint+=.33*bell((lobe+.792)*7.4)+.48*bell((R.z+.721)*14.);
    glint*=.841+.15*cos(h*3.23+clock*2.7);
    float brush=.135*grain.a+.051*wear.a+.064*grain.b;
    vec3 copper=vec3(.847,.354,.104)*(.65+.44*R.z+brush)+vec3(1.,.844,.534)*glint;
    copper+=vec3(.258,.116,.021)*pow(1.-clamp(dot(N,V),0.,1.),2.);
    float edge=min(min(uv.x,1.-uv.x),min(uv.y,1.-uv.y));
    copper=mix(copper,vec3(1.,.827,.62),.83*(1.-smoothstep(.0,.0013,edge)));
    float rim=exp(-abs(fract(h*4.)-.5)*120.);
    copper*=1.-.247*rim;
    color=vec4(copper,1.);
}
