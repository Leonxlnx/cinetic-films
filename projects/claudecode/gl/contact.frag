#version 330
/*params*/
in vec2 vCoord;
out vec4 fragColor;
// The closest point of the projected signed bar is a capsule swept from the
// receiving plane to the face. The penumbra widens outward from each foot.
vec2 castOnPaper(Column bar,vec2 point){
    vec2 sweep=vec2(.191,.237)*bar.depth;
    vec2 r=point-vec2(bar.center,uPrint.x);
    float lineY=clamp(r.x/max(.001,sweep.x),.0,1.)*sweep.y;
    float endY=clamp(r.y-lineY,-bar.h.x+bar.rad,bar.h.y-bar.rad);
    vec2 from=r-vec2(.0,endY);
    float q=clamp(dot(from,sweep)/max(.001,dot(sweep,sweep)),.0,1.);
    float d=length(from-sweep*q)-bar.rad;
    float penumbra=.68+q*bar.depth*.073;
    float coverage=1.-smoothstep(-penumbra,penumbra,d);
    float base=length(vec2(r.x,r.y-clamp(r.y,-bar.h.x+bar.rad,bar.h.y-bar.rad)))-bar.rad;
    float stick=exp2(-max(.0,base)*.39);
    float occlusion=coverage*mix(.27,.151,q)+.15*stick;
    return vec2(occlusion,occlusion*(1.-smoothstep(-2.,2.,bar.distance)));
}
void main(){
    vec2 point=vCoord+vec2(960.,537.6);
    int n=textureSize(uWave,0).x;
    int index=int(floor((point.x-160.)*float(n)/1600.));
    vec2 weight=vec2(.0);
    for(int k=-6;k<=1;k++){
        if(index+k<0 || index+k>=n)continue;
        Column b=columnAt(index+k);
        weight=max(weight,castOnPaper(b,point));
    }
    float alpha=weight.x*min(1.,uMotion.y*1.52);
    vec3 bounced=mix(vec3(.12,.078,.045),vec3(.39,.118,.043),weight.y/.34);
    fragColor=vec4(bounced*alpha,alpha);
}
