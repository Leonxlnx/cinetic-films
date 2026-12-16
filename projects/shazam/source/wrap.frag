in vec3 world;
in vec3 normal;
in vec2 st;
flat in int panel;
uniform sampler2D ice;
uniform vec3 spindle;
out vec4 color;
void main(){
    vec3 r=norm(world-eye);
    vec3 N=norm(normal);
    bool innerFace=dot(r,N)>.0;
    if(innerFace)N=-N;
    vec3 off=vec3(st*1.1,.0);
    float pulp=texture(fields,st*4.116).r;
    float grain=texture(fields,st*13.035).g;
    float shine=dot(reflect(r,N),light);
    float lightA=sat(dot(N,light));
    vec3 stock=vec3(1.43,1.27,1.047);
    vec3 blue=vec3(.006,.161,.62);
    vec3 coral=vec3(1.021,.035,.01);
    vec3 wall=stock*.67;
    vec3 c=stock;
    float handoff=smoothstep(55.421,55.98,progress);
    float outer=0.;
    if(panel==0){
        c=mix(stock,blue,.041);
        float shadow=length(world.xy-spindle.xy+vec2(-.052,.049))-1.681;
        float d=spindle.z-world.z;
        c*=1.-(1.-smoothstep(-.029,.056+.46*d,shadow))*.77;
        c*=1.-exp(-sq((shadow+.018)*17.))*.236;
        c*=paperShade(world);
    }else if(panel==1){
        if(innerFace){
            vec2 uv=vec2(1.-st.x,st.y);
            float title=texture(ice,vec2(uv.x,uv.y*.88+.045)).r;
            vec3 photo=photograph(vec2(uv.x,.43+uv.y*.537));
            vec2 q=uv-.5;
            float line=uv.y+.087*sin(uv.x*4.214);
            c=mix(blue,vec3(.006,.332,1.11),smoothstep(.0,.891,uv.y));
            vec3 stamped=mix(cream,vec3(.437,.974,1.61),smoothstep(.18,.79,uv.y));
            stamped*=.73+.53*lum(photo);
            c=mix(c,stamped,title);
            c*=1.-exp(-sq((1.-uv.x)*51.))*.41;
        }else{
            c=silk(st,photograph(st));
            outer=1.;
            c*=1.-.33*exp(-sq((st.x-.013)*131.));
            c+=vec3(.231,.214,.178)*exp(-sq((st.x-.018)*248.));
        }
    }else if(panel==2){
        c=mix(blue,coral,smoothstep(.03,.309,st.y));
        c*=.93+.07*sin(st.x*63.1);
    }else if(panel==3||panel==4||panel==8||panel==9){
        c=innerFace?blue:coral;
        c*=.72+.28*st.y;
    }else{
        c=wall;
        c*=.73+.24*grain;
    }
    float lacquer=pow(sat(shine),68.);
    float edge=pow(1.-sat(-dot(N,r)),3.16);
    float scatter=pow(sat(shine),7.);
    c*=.74+.31*lightA+.068*(pulp-.5)+.043*(grain-.5);
    c+=vec3(.41,.364,.26)*(.76*lacquer+.12*scatter+.147*edge);
    if(outer>.0)c=mix(c,silk(st,photograph(st)),handoff);
    color=vec4(c,1.);
}
