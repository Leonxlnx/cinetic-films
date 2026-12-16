#version 430
#include stage
layout(location=0) in vec3 position;
layout(location=1) in vec3 normal;
layout(location=2) in vec2 data;
out vec3 v_world;
out vec3 v_normal;
out vec3 v_local;
out vec2 v_data;
out float v_depth;
void main(){
 vec3 p=position;
 vec3 n=normal;
 if(data.x==5.){
     float r=length(p.xy);
     p.z+=skin(r);
     float slope=(skin(r+.002)-skin(r-.002))/.004;
     n=normalize(vec3(-slope*p.xy/max(.02,r),1.));
 }
 if(data.x==8.){
     float radial=exp(-p.z/.052)*(1.-smoothstep(.051,.092,p.z));
     float squeeze=exp(-p.z/.024);
     p.xy*=1.+.119*u_compression*radial;
     p.z+=.021*u_compression*squeeze;
     n.xy*=1.-.875*u_compression*squeeze;
     n=normalize(n);
 }
 vec4 world=u_obj*vec4(p,1.);
 v_world=world.xyz;
 mat3 model=mat3(u_obj);
 vec3 axes=vec3(dot(model[0],model[0]),dot(model[1],model[1]),dot(model[2],model[2]));
 v_normal=normalize(model*(n/max(vec3(.000001),axes)));
 v_local=p;
 v_data=data;
 vec4 q=u_cam*world;
 // Register the full silhouette of each key to its vector cap at a flat gate.
 bool cap=(u_profile==1&&data.x==18.)||(u_profile==2&&(data.x==13.||data.x==16.));
 if(cap&&u_flat>.0){
     vec4 fixedQ=u_cam*u_obj*vec4(p.xy,.0,1.);
     q.xy=mix(q.xy,fixedQ.xy*(q.w/fixedQ.w),u_flat);
 }
 q.xy+=u_shift*q.w;
 gl_Position=q;
 v_depth=q.w;
}
