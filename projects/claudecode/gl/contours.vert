#version 330
// Nine records per shutter position keep the three projected surfaces exact.
// Camera basis, size, sampled interval, sections, taper and central opening.
uniform sampler2D uWave;
uniform vec4 uState[9],uOpen[9],uClose[9];
uniform vec2 uOutput;
uniform vec4 uIntegration;
out vec2 vEdge,vAudio;
out vec3 vSurface;
out vec4 vCover,vTravel;
flat out float vDepth,vKey;

vec3 at(vec4 state[9],vec2 pt,float depth){
    return state[0].xyz + pt.x*state[1].xyz + pt.y*state[2].xyz + depth*state[3].xyz;
}
vec2 screen(vec3 q){
    return q.xy/max(.025,q.z);
}
float spread(float d){
    return .15*d+.85*pow(d,1.35);
}
float across(vec4 state[9],float branch,float col,float depth){
    return branch*(state[8].x+state[4].x*(1.+state[8].w)*col+state[7].y*spread(depth));
}
vec2 profile(vec4 state[9],float branch,float col,float d,out vec4 audio,out float taper){
    vec4 body=state[4],wave=state[5],deck=state[6],form=state[7],gap=state[8];
    float clock=wave.x+branch*wave.y*col+d*deck.z;
    if(branch<0.)clock+=form.z;
    if(state[1].w>.001){
        float margin=.5/float(textureSize(uWave,0).x);
        clock=mix(clock,clamp(clock,margin,1.-margin),state[1].w);
    }
    float band=clamp(wave.z+wave.w*d,.0,1.);
    audio=textureLod(uWave,vec2(clock,band),0.);
    if(branch<.0 && state[0].w>.0001){
        float opposite=wave.x+branch*wave.y*(1.-col)+d*deck.z;
        audio=mix(audio,textureLod(uWave,vec2(opposite,band),0.),state[0].w);
    }
    taper=gap.y<.1?1.:smoothstep(.0,gap.y+.001,col*body.x);
    vec2 h=mix(audio.rg,clamp(vec2(audio.z*.28)+audio.rg*(.54+.62*audio.w),0.,1.),deck.w*d);
    h=mix(h,h.yx,form.x);
    h=max(vec2(.004),h)*body.y*(1.+form.w*d)*taper;
    vec2 face=h*vec2(-1.,1.);
    // The upper plate grows out of the left bank, the lower one out of the
    // right. Their sides remain in the same order, even during the turn.
    float inside=gap.z+body.y-((branch<0.)?h.x:h.y);
    float outside=gap.z+body.y+1400.;
    vec2 full=branch<0.?vec2(-outside,-inside):vec2(inside,outside);
    return mix(face,full,gap.w)+d*body.w;
}
vec4 locate(vec4 state[9],float side,float p,float d){
    vec4 a;
    float taper;
    vec2 boundaries=profile(state,side,p,d,a,taper);
    float x=across(state,side,p,d);
    float z=state[4].z*d;
    return vec4(screen(at(state,vec2(x,boundaries.x),z)),
                screen(at(state,vec2(x,boundaries.y),z)));
}
float along(vec4 state[9],float side,float col,float d){
    // Follow the same sample of sound through a change in measured interval.
    // A shifted waveform moves in x as well as changing its signed envelope.
    if(uState[2].w<.001)return col;
    float clock=uState[5].x+side*uState[5].y*col+d*uState[6].z;
    float drift=(clock-state[5].x-d*state[6].z)/(side*state[5].y);
    return mix(col,drift,uState[2].w);
}
vec2 chooseEnd(vec4 ends,float end){return mix(ends.xy,ends.zw,end);}

void main(){
    float branch=float((gl_InstanceID&1)*2-1);
    float stepLayer=1./max(1.,uState[6].x-1.);
    float d=max(.0,1.-float(gl_InstanceID>>1)*stepLayer);
    float stepCol=1./uState[6].y;
    float col=float(gl_VertexID>>1)*stepCol;
    float edge=float(gl_VertexID&1);
    float x=across(uState,branch,col,d);
    float z=d*uState[4].z;
    float taper;
    vec4 audio;
    vec2 ys=profile(uState,branch,col,d,audio,taper);
    float y=mix(ys.x,ys.y,edge);
    float span=ys.y-ys.x;
    vec4 travel=locate(uClose,branch,along(uClose,branch,col,d),d)
              -locate(uOpen,branch,along(uOpen,branch,col,d),d);
    vec2 current=screen(at(uState,vec2(x,y),z));
    vec4 prev=locate(uState,branch,max(.0,col-stepCol),d);
    vec4 next=locate(uState,branch,min(1.,col+stepCol),d);
    vec2 edgeVec=chooseEnd(next-prev,edge);
    vec2 normal=vec2(-edgeVec.y,edgeVec.x)/max(.001,length(edgeVec));
    vec2 up=screen(at(uState,vec2(x,y+1.),z))-current;
    float projected=abs(dot(normal,up));
    float sweep=min(uIntegration.x,abs(dot(normal,chooseEnd(travel,edge))));
    float pad=(1.34*1920./uOutput.x+.59*sweep)/max(.092,projected);
    pad=clamp(pad,1.,uState[3].w);
    y+=(edge*2.-1.)*pad;
    vec3 anchor=at(uState,vec2(x,y),z);
    gl_Position=vec4(anchor.xy/vec2(960.,540.)-anchor.zz,0.,anchor.z);
    // Intersect the actual neighbouring projection before calculating shadow.
    float nearD=max(.0,d-stepLayer);
    vec3 nearOrigin=uState[0].xyz+uState[3].xyz*(nearD*uState[4].z);
    vec2 uv=screen(anchor);
    mat2 plane=mat2(uState[1].xy-uv*uState[1].z,uState[2].xy-uv*uState[2].z);
    vec2 pt=inverse(plane)*(uv*nearOrigin.z-nearOrigin.xy);
    float nf=(branch*pt.x-uState[7].y*spread(nearD)-uState[8].x)/(uState[4].x*(1.+uState[8].w));
    bool continuous=uState[8].w<.001 && uState[8].y<.1 && abs(uState[8].x)<.01 && abs(uState[7].y)<.01;
    float adjacent=branch;
    if(continuous && nf<.0){adjacent=-branch;nf=-nf;}
    vec4 nearAudio;
    float nearTaper;
    vec2 nearY=profile(uState,adjacent,nf,nearD,nearAudio,nearTaper);
    float valid=(d<.5*stepLayer || nf<.0 || nf>1.)?0.:1.;
    vCover=vec4(nearY.x-pt.y,pt.y-nearY.y,valid,taper);
    vEdge=vec2(edge,1.-edge)*(span+2.*pad)-pad;
    vSurface=vec3(x,y,branch<.0?uState[8].w:.0);
    vTravel=travel;
    vAudio=audio.ba;
    vDepth=d;
    vKey=(1.-d)*uState[6].x+(continuous?.0:branch*11.);
}

