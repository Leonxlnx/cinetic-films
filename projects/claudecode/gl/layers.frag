#version 330
uniform vec3 uDark,uMid,uHot,uLip;
uniform vec4 uEdge;     // highlight position, width, abrasion, opacity
uniform vec4 uFinish;   // edge width, opacity, depth tint, face pattern
uniform vec4 uLens;     // chroma shift per layer, wire, extinction, glow
uniform vec2 uOutput;
in vec2 vEdge;
in vec3 vSurface;
in vec2 vAudio;
in vec4 vCover;
flat in float vDepth;
flat in float vKey;
out vec4 fragColor;
float hash12(vec2 p){
    vec3 n=fract(vec3(p.xyx)*.1031);
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
void main(){
    vec2 view=gl_FragCoord.xy/uOutput*vec2(1920.,1080.);
    vec2 d=max(vEdge,vec2(.0001));
    float edge=min(d.x,d.y);
    float deriv=max(fwidth(edge),.7);
    float dist=edge/deriv;
    float side=1.-2.*smoothstep(.05,.95,vSurface.z);
    float curve=mix(clamp(dFdx(d.x)/max(.7,fwidth(d.x)),-1.,1.),
                    clamp(dFdx(d.y)/max(.7,fwidth(d.y)),-1.,1.),smoothstep(.31,.69,vSurface.z));
    float cover=smoothstep(.0,1.0,dist)*smoothstep(.0001,.017,vCover.w);
    float m=hash12(floor(vSurface.xy+vec2(.0,37.*vKey)))-.5;
    float phase=vDepth;
    float variance=.024*sin(21.3*vKey);
    float crest=exp2(-edge*.023);
    float bevel=exp2(-dist*1.17/max(.18,uFinish.x));
    float body=smoothstep(0.,1.,.515+side*.082+variance+uFinish.z*(phase-.38)
                          +.32*crest+.19*vAudio.x-.33*vSurface.z);
    float x=view.x-uEdge.x+.28*(view.y-540.)-.19*vSurface.x+62.*vDepth;
    float spec=exp2(-pow(abs(x/uEdge.y),2.));
    float front=clamp(curve*.25+.58+.17*side,0.,1.);
    body+=spec*(.08+.22*crest)*front;
    body-=uLens.z*vDepth*.28;
    float q=clamp(body+uLens.x*variance,0.,1.);
    vec3 base=mix(uDark,uMid,smoothstep(.0,.63,q));
    base=mix(base,uHot,smoothstep(.57,1.04,q));
    float gleam=(.24+.54*front+.29*spec)*bevel;
    vec3 col=mix(base,uLip,clamp(gleam,0.,1.));
    col+=.047*pow(spec,3.)*crest*(.65+uLens.w);
    float shadow=max(vCover.x,vCover.y);
    float occlusion=(.27*exp2(-max(.0,shadow)*.068)+.13*exp2(-max(.0,shadow)*.018));
    col*=1.-vCover.z*occlusion*(1.-.56*bevel);
    float fiber=fract(vSurface.x*.135);
    float hatch=(smoothstep(.10,.35,fiber)-smoothstep(.66,.86,fiber));
    float prints=1.-smoothstep(.28,.65,fwidth(vSurface.x*.135));
    col+=m*uEdge.z+uFinish.w*(hatch-.5)*prints*(1.-.48*phase)*.134;
    float wire=1.-smoothstep(.38,1.4,dist/max(.35,uFinish.x));
    cover*=mix(uFinish.y,wire,uLens.y);
    cover*=uEdge.w;
    fragColor=vec4(col*cover,cover);
}

