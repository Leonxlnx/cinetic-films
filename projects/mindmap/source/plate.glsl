#version 330
uniform vec2 size;
uniform sampler2D title;
uniform float time;
uniform float skew;
uniform float turns;
uniform float layers;
uniform float lens;
uniform float style;
out vec4 Frag;
const vec3 ink=vec3(.043,.047,.056);
const vec3 red=vec3(1.,.092,.147),green=vec3(.053,.912,.429),gold=vec3(1.,.932,.057);
float sat(float x){return clamp(x,0.,1.);}
float hash(vec2 p3){
    vec3 p=fract(vec3(p3.xyx)*vec3(.1031,.1030,.0973));
    p+=dot(p,p.yzx+33.33);
    return fract((p.x+p.y)*p.z);
}
vec2 rotate(vec2 p,float a){
    return mat2(cos(a),-sin(a),sin(a),cos(a))*p;
}
float letter(vec2 p){
    vec2 tex=vec2(textureSize(title,0));
    vec2 uv=p/tex*1.615+.5;
    float d=textureLod(title,uv,0).r/1.615;
    return d;
}
float line(float d,float w,float aa){return 1.-smoothstep(w-aa,w+aa,abs(d));}
vec2 sheet(vec2 q,float phase,float dir,float roll){
    float angle=phase*phase*turns;
    vec2 p=rotate(q,angle*dir);
    float scale=1.+phase*roll*.4;
    p/=scale;
    p.x-=phase*dir*440.;
    p.y-=phase*dir*(594.+sin(phase*4.)*102.);
    p.y+=phase*phase*roll*p.x*.67;
    p.x+=phase*phase*roll*p.y*.31;
    return p;
}
vec2 ribbon(vec2 q,float dir,float offset){
    float aa=.86*1920./size.x/lens;
    float v=0.,face=0.;
    const int steps=27;
    for(int i=steps;i>=0;i--){
        float k=float(i);
        float u=k/float(steps);
        float z=u*(.68+u*.36);
        float space=time*(z+offset);
        vec2 o=sheet(q,space,dir,skew);
        float d=letter(o);
        float alpha=smoothstep(-aa,aa,d);
        float amount=pow(sat(1.-u),.55);
        float light=sin(7.*u-time*3.)*.28+.73;
        float falloff=.25+.68*exp(-abs(d)*.012);
        float edge=line(d,1.3,aa);
        float glow=.19*exp(-abs(d)*.085);
        float w=amount*(.22+.78*light);
        float shine=mix(.56,1.,exp(-abs(d)*.05));
        float near=i==0?1.:0.;
        float strength=mix(w,1.,near);
        if(style<.5){
            v=mix(v,(falloff*.76+.11)*w,alpha);
            v+=edge*.25*w+glow*.42*strength;
        }else if(style<1.5){
            v=mix(v,shine*(.5+.5*edge)*w,alpha);
            v+=edge*.14*w+glow*.38*strength;
        }else{
            float aa2=1.5*aa;
            v=mix(v,v*.74,alpha);
            v=mix(v,.97*w,line(d,.75+1.6*pow(sat(1.-u),2.),aa2));
        }
        if(i==0){face=alpha;v=mix(v,1.,alpha);}
    }
    return vec2(v,face);
}
void main(){
    vec2 uv=(gl_FragCoord.xy/size.xy-.5)*vec2(1920.,1080.);
    vec2 q=rotate(uv,.00)*vec2(1.,1.)/lens;
    q.y+=q.x*.02;
    vec2 a=ribbon(q,-1.,layers);
    vec2 b=ribbon(q, 1.,layers);
    float grain=(hash(gl_FragCoord.xy)-.5);
    float bleed=min(a.x,b.x);
    vec3 color=ink*(1.-sat(max(a.x,b.x)))+a.x*red+b.x*green+bleed*(gold-red-green);
    color+=grain*.024;
    Frag=vec4(color,1.);
}

