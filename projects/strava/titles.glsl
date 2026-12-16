// GPU compositing of pre-rasterised letter shapes at 2x native height.
#ifdef TYPE_V
uniform vec4 rect;
uniform float signY;
out vec2 st,screen;
void main(){
    st=vec2(float(gl_VertexID&1),float((gl_VertexID>>1)&1));
    screen=rect.xy+st*rect.zw;
    vec2 ndc=screen/vec2(960.,540.)-1.;
    gl_Position=vec4(ndc.x,signY*ndc.y,0.,1.);
}
#endif
#ifdef TYPE_F
in vec2 st,screen;
uniform sampler2D ink;
uniform vec2 gate;
uniform vec4 dye;
uniform int effect;
uniform float edgeX;
out vec4 outPixel;
float sat(float x){return clamp(x,0.,1.);}
void main(){
    float opacity=1.;
    if(effect==0){
        float px=max(1.,fwidth(screen.y));
        opacity=texture(ink,st,-.24).r;
        opacity*=sat(.5+min(screen.y-gate.x,gate.y-screen.y)/px);
    }else if(effect==1){
        vec2 axis=vec2(1400.,-260.);
        float d=sat(dot(screen-vec2(175.,710.),axis)/dot(axis,axis));
        opacity=d<.4?mix(.43,.34,d/.4):mix(.34,.058,(d-.4)/.6);
    }else if(effect==2){
        float d=screen.x-(edgeX-550.*(screen.y+30.)/1150.);
        opacity=sat(.5+d/max(fwidth(d),.01));
    }
    if(opacity<.0001)discard;
    outPixel=vec4(dye.rgb,dye.a*opacity);
}
#endif
#ifdef EXP_V
void main(){
    vec2 st=vec2(float((gl_VertexID<<1)&2),float(gl_VertexID&2));
    gl_Position=vec4(st*2.-1.,0.,1.);
}
#endif
#ifdef EXP_F
uniform sampler2D sampleImage;
uniform float amount;
out vec4 outPixel;
void main(){
    ivec2 p=ivec2(gl_FragCoord.xy);
    p.y=textureSize(sampleImage,0).y-1-p.y;
    outPixel=texelFetch(sampleImage,p,0)*amount;
}
#endif
