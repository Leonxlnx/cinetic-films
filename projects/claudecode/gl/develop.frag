#version 330
in vec2 vPoint;
out vec4 fragColor;
uniform sampler2D uBase;
uniform vec4 uLine; // line normal, offset, softening px per 1000 px
uniform vec4 uTrail; // linear, radial, angular
uniform vec4 uCentre; // blur centre, near, far
uniform vec4 uGrade; // tint, grain
uniform float uScale;
uniform int uProjected;
uniform mat3 uBefore,uAfter;
uniform float uLight;
const vec2 size=vec2(1920.,1080.);
float noise(vec2 p){
    vec3 n=fract(vec3(p.xyx)*.1031);
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
void main(){
    vec2 uv=vPoint/size, from=vPoint-uCentre.xy;
    vec2 vel=(uTrail.xy+uTrail.z*from+uTrail.w*vec2(-from.y,from.x));
    float flow=smoothstep(uCentre.z,uCentre.w,length(from));
    vec2 arc=vec2(0.);
    bool paper=uProjected!=0;
    if(paper){
        vec3 a=uBefore*vec3(vPoint,1.);
        vec3 b=uAfter*vec3(vPoint,1.);
        vec2 start=a.xy/a.z;
        vec2 finish=b.xy/b.z;
        vel+=finish-start;
        arc=(start+finish-vPoint*2.)*flow*2./size;
    }
    vel*=flow;
    float defocus=clamp(abs(dot(vPoint,uLine.xy)-uLine.z)*uLine.w*.001-.35,0.,24.);
    float width=length(vel);
    float m=noise(floor(vPoint));
    vec3 col=texture(uBase,uv).rgb;
    if(defocus>.3||width>.65){
        vec3 acc=vec3(0.);
        float acuity=max(6.+defocus*.96*uScale,2.+width*.93*uScale);
        int n=int(clamp(ceil(acuity),7.,paper?47.:31.));
        vec2 delta=vel/size;
        vec2 p=vec2(.81,.59);
        float weight=.0;
        for(int i=0;i<47;i++){
            if(i==n)break;
            float t=(float(i)+.39+.22*m)/float(n);
            p=mat2(-.737,-.675,.675,-.737)*p;
            float q=t-.5;
            float radius=paper?fract(.21+float(i)*.362807+.11*m):t;
            vec2 shift=q*delta+q*q*arc+defocus*sqrt(radius)*p/size;
            vec3 ink=texture(uBase,uv+shift).rgb;
            // End the turn with the same rectangular shutter as the
            // tabulated exposure of the independent strokes that follows.
            float w=paper?1.-.84*q*q*(1.-smoothstep(.76,1.,uLight)):1.;
            if(paper)ink=mix(ink,ink*ink,uLight);
            acc+=ink*w;
            weight+=w;
        }
        acc/=weight;
        if(paper){
            float f=1.-uLight;
            acc=2.*acc/max(vec3(.001),f+sqrt(f*f+4.*uLight*acc));
        }
        col=mix(col,acc,smoothstep(.15,.77,max(defocus,width)));
    }
    col*=uGrade.rgb;
    col+=(m-.5)*uGrade.a;
    fragColor=vec4(col,1.);
}

