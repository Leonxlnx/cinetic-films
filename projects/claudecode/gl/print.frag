#version 330
in vec2 vAt;
flat in vec2 vDim;
flat in vec4 vPrint,vTint,vStyle,vClip,vTrails,vAlt;
uniform sampler2D uMasks;
uniform vec2 uOutput;
uniform vec3 uExposure;
out vec4 fragColor;
const vec2 atlas=vec2(8192.,4096.);
float box(vec2 at){
    float r=vStyle.y;
    vec2 p=abs(at)-.5*vDim+r;
    return length(max(p,0.))+min(0.,max(p.x,p.y))-r;
}
float mask(vec2 at,float lod){
    vec2 off=(at/vDim+.5)*vPrint.zw;
    vec2 outD=abs(off-.5*vPrint.zw)-.5*vPrint.zw;
    if(max(outD.x,outD.y)>11.)return 0.;
    return textureLod(uMasks,(vPrint.xy+off)/atlas,lod).r;
}
float shape(vec2 at,float aa,float lod){
    if(vStyle.x<.5){
        float d=box(at);
        if(vStyle.z>0.)d=abs(d+.5*vStyle.z)-.5*vStyle.z;
        if(vStyle.w>0.)return 1.-smoothstep(-aa-vStyle.w*1.8,aa+vStyle.w*1.8,d);
        return clamp(.5-.5*d/aa,0.,1.);
    }
    return mask(at,lod);
}
void main(){
    vec2 screen=gl_FragCoord.xy/uOutput*vec2(1920.,1080.);
    vec2 edge=min(screen-vClip.xy,vClip.zw-screen);
    float cover=clamp(min(edge.x,edge.y)*uOutput.x/1920.+.5,0.,1.);
    vec2 px=fwidth(vAt);
    mat2 area=mat2(dFdx(vAt),dFdy(vAt));
    if(cover<.001)discard;
    float aa=max(.12,.58*max(px.x,px.y));
    vec2 texel=vPrint.zw/vDim;
    float lod=clamp(log2(max(.6,max(texel.x*(px.x+vStyle.w*1.3),texel.y*(px.y+vStyle.w*1.3)))),0.,3.7);
    vec2 delta=vTrails.xy;
    if(abs(vStyle.x)>1.5){
        // A line of printed code can move on a different scale from its
        // background and from its own number. Its glyphs stay on the baseline.
        delta+=vAt*vTrails.zw;
    }else if(vStyle.x<-.5){
        // A shrinking capsule has two velocities. Sample the travelling ends
        // independently inside this sliver of time. Leave the body untouched.
        float side=smoothstep(-.35,.35,vAt.x/vDim.x);
        float distance=mix(delta.x,delta.y,side);
        float affected=.5*vDim.x-vStyle.y-abs(vAt.x);
        delta=vec2(affected<.5*abs(distance)+aa*1.6?distance:.0,.0);
    }
    float travel=length(delta);
    float a=0.;
    if(travel<.62){
        a=shape(vAt,aa,lod);
        if(vStyle.x>.5&&uExposure.x>.01&&lod>.08&&vStyle.w<.85){
            float small=clamp(lod-uExposure.x,.0,3.8);
            float b=.0;
            if(uExposure.y<1.5){
                b=mask(vAt,small);
            }else if(uExposure.y<2.5){
                vec2 v=(area[0]+area[1])*.25;
                vec2 h=(area[0]-area[1])*.25;
                b=.25*(mask(vAt+v,small)+mask(vAt-v,small)+mask(vAt+h,small)+mask(vAt-h,small));
            }else{
                for(int yt=-1;yt<2;yt++)for(int xt=-1;xt<2;xt++)
                    b+=mask(vAt+area*(vec2(xt,yt)/3.),small)/9.;
            }
            float keep=smoothstep(.08,.69,lod)*(1.-smoothstep(.0,.85,vStyle.w));
            keep*=1.-smoothstep(.26,.65,travel);
            b=clamp((b-.5)*(1.+uExposure.z)+.5,.0,1.);
            a=mix(a,b,keep);
        }
    }else{
        // Measure the movement after projection. Oblique type and a pointer
        // over a close crop do not have the same sampling rate as the desktop.
        float distance=length(inverse(area)*delta);
        float interval=vStyle.x>.5?.92:max(1.,.51*vStyle.w);
        int taps=int(clamp(ceil(distance/interval)+1.,3.,33.));
        float stepSize=distance/float(taps);
        float ll=clamp(lod+.5*log2(max(1.,stepSize)),0.,3.9);
        float norm=.0;
        for(int i=0;i<33;i++){
            if(i==taps)break;
            float t=(float(i)+.5)/float(taps)-.5;
            float w=1.-1.12*t*t;
            a+=shape(vAt+t*delta,aa,ll)*w;
            norm+=w;
        }
        a/=norm;
    }
    float opacity=vTint.a*a*cover;
    if(opacity<.0005)discard;
    vec3 tint=vTint.rgb;
    if(vAlt.a!=0.){
        float t=clamp(dot(vAt/vDim,vTrails.zw)+.5,0.,1.);
        tint=mix(tint,vAlt.rgb,t);
    }
    fragColor=vec4(tint*opacity,opacity);
}

