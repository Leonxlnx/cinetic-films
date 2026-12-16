#version 330
// Successive cut edges through the signed waveform at different bandwidths.
uniform sampler2D uWave;
uniform vec3 uOrigin,uRight,uDown,uDepth;
uniform vec4 uBody;     // timeline extent, scale, depth, camera lift
uniform vec4 uSound;    // sample centre, half time interval, resolution, resolution slope
uniform vec4 uGap;      // stop before origin, soft onset, opening, outward wall
uniform vec4 uStack;    // layers, width columns, drift, signed variation
uniform vec4 uShape;    // bias, fan, registration, height decay
uniform vec4 uEdge;     // highlight position, width, abrasion, layer opacity
out vec2 vEdge;
out vec3 vSurface;
out vec2 vAudio;
out vec4 vCover;
flat out float vDepth;
flat out float vKey;
void main(){
    float branch=float((gl_InstanceID&1)*2-1);
    float d=1.-float(gl_InstanceID>>1)/max(1.,uStack.x-1.);
    float col=float(gl_VertexID>>1)/uStack.y;
    float signEdge=float(gl_VertexID&1);
    float x=branch*(uGap.x+uBody.x*col);
    float z=d*uBody.z;
    float q=.15*d+.85*pow(d,1.35);
    float s=uSound.x+branch*uSound.y*col+d*uStack.z;
    float level=clamp(uSound.z+uSound.w*d,0.,1.);
    vec4 sound=textureLod(uWave,vec2(s,level),0.);
    float trans=clamp(1.6*sound.z-.56*sound.w,0.,1.);
    float taper=uGap.y<.1?1.:smoothstep(.0,uGap.y+.001,col*uBody.x);
    vec2 h=sound.rg;
    h=mix(h,clamp(vec2(sound.z*.28)+h*(.54+.62*sound.w),0.,1.),uStack.w*d);
    h=mix(h,h.yx,uShape.x);
    float response=1.+uShape.w*d;
    h=max(vec2(.004),h)*uBody.y*response*taper;
    float height=max(.0,mix(h.x,h.y,signEdge));
    float face=mix(-h.x,h.y,signEdge);
    float inner=branch*(uGap.z+uBody.y-((branch<0.)?h.x:h.y));
    float outer=branch*(uGap.z+uBody.y+1400.);
    float boundary=mix(inner,outer,signEdge);
    float y=mix(face,boundary,uGap.w);
    float span=mix(h.x+h.y,abs(inner-outer),uGap.w);
    x=mix(x,(col-.5)*2.*uBody.x,uGap.w);
    x+=branch*uShape.y*q;
    y+=d*uBody.w;
    vec3 anchor=uOrigin+uRight*x+uDown*y+uDepth*z;
    gl_Position=vec4(anchor.xy/vec2(960.,540.)-anchor.zz,0.,anchor.z);
    // Trace to the adjacent, nearer slice. This is the contact shadow just
    // outside that slice on this one, measured in the receiver's own units.
    float stepLayer=1./max(1.,uStack.x-1.);
    float nearD=max(.0,d-stepLayer);
    float nearQ=.15*nearD+.85*pow(nearD,1.35);
    vec3 nearOrigin=uOrigin+uDepth*(nearD*uBody.z);
    vec2 uv=anchor.xy/max(.012,anchor.z);
    mat2 plane=mat2(uRight.xy-uv*uRight.z,uDown.xy-uv*uDown.z);
    vec2 pt=inverse(plane)*(uv*nearOrigin.z-nearOrigin.xy);
    float nx=pt.x-branch*uShape.y*nearQ;
    float nf=mix((branch*nx-uGap.x)/uBody.x,.5+.5*nx/uBody.x,uGap.w);
    vec4 next=textureLod(uWave,vec2(uSound.x+branch*uSound.y*nf+nearD*uStack.z,
                                  clamp(uSound.z+uSound.w*nearD,0.,1.)),0.);
    vec2 nh=mix(next.rg,clamp(vec2(next.z*.28)+next.rg*(.54+.62*next.w),0.,1.),uStack.w*nearD);
    nh=mix(nh,nh.yx,uShape.x);
    nh=max(vec2(.004),nh)*uBody.y*(1.+uShape.w*nearD)*(uGap.y<.1?1.:smoothstep(0.,uGap.y+.001,nf*uBody.x));
    float ny=pt.y-nearD*uBody.w;
    vec2 shade=mix(vec2(-ny-nh.x,ny-nh.y),
                   vec2((uGap.z+uBody.y-((branch<0.)?nh.x:nh.y))-branch*ny,-500.),uGap.w);
    vCover=vec4(shade,(d<.5*stepLayer || nf<.0 || nf>1.)?0.:1.,taper);
    vEdge=vec2(signEdge,1.-signEdge)*span;
    vSurface=vec3(x,y,signEdge);
    vAudio=sound.ba;
    vDepth=d;
    vKey=(1.-d)*uStack.x+branch*11.;
}

