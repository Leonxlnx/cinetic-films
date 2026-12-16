#version 330
// All camera and product dimensions are millimeters.
in vec3 position;
in vec3 norm;
in vec3 materialJointKey;
uniform mat4 vp;
uniform vec4 stroke;
uniform vec2 hinge;
out vec3 local;
out vec3 wpos;
out vec3 wn;
out vec3 ln;
flat out int kind;
flat out int key;
void main(){
 vec3 p=position;
 if(materialJointKey.y>0.5){
  mat3 h=mat3(1.,0.,0.,0.,hinge.x,hinge.y,0.,-hinge.y,hinge.x);
  wpos=h*p+vec3(0.,.44,-104.5);
  wn=h*norm;
 }else{
  if(abs(materialJointKey.z-stroke.x)<.1&&stroke.x>.5)p.y-=stroke.y;
  if(abs(materialJointKey.z-stroke.z)<.1&&stroke.z>.5)p.y-=stroke.w;
  wpos=p;
  wn=norm;
 }
 gl_Position=vp*vec4(wpos,1);
 local=p;
 ln=norm;
 kind=int(materialJointKey.x+.01);
 key=int(materialJointKey.z+.01);
}
