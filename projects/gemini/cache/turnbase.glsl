in vec4 pos;
in vec4 angle;
in vec3 local;
uniform sampler2D stock;
void main(){
 float s=angle.x;
 vec3 n=normalize(cross(dFdx(local),dFdy(local)));
 float z=local.z;
 float shadow=1.-.327*s-.218*(1.-sat(z/25.+.5))*s;
 vec3 color;
 if(pos.w>.5){
   color=texture(stock,.5+pos.xy/FRAME).rgb;
   color*=shadow;
 }else if(pos.w<-.5){
   color=typeImage(pos.xy);
   color*=shadow;
 }else{
   vec3 bright=angle.z<.5?vec3(1.,.823,.313):angle.z<1.5?vec3(.817,1.,.521):vec3(.43,.927,1.);
   float line=lines(pos.z+.236,.112,.522);
   color=mix(ink,bright,(.466+.21*pos.z+.31*line)*s);
 }
 color+=s*vec3(.054,.061,.047)*sat(n.x+n.y*.5);
 fragColor=vec4(color,1.);
}
