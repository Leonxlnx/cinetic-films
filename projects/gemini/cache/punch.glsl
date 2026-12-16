in vec4 pos;
in vec4 angle;
in vec3 local;
uniform sampler2D stock;
in vec4 above;
float receive(){
 if(angle.w<.5)return 0.;
 // Project the whole upper rectangle onto a plane normal to the key.
 // Length controls penumbra width. Closed ink edges stay shadowless.
 vec2 q=local.yz-above.zw;
 vec2 plane=vec2(.805,.593);
 vec2 light=vec2(-plane.y,plane.x);
 float along=-dot(q,light);
 float crossRay=abs(dot(q,plane));
 vec2 axis=above.xy;
 float k=axis.y;
 float breadth=(45.-1.3*k)*abs(dot(axis,plane))+(1.1+11.8*k)*abs(dot(vec2(-k,axis.x),plane));
 float width=clamp(1.7+.177*along,1.3,15.2);
 float occ=1.-smoothstep(breadth-width,breadth+width,crossRay);
 return occ*smoothstep(.0,17.,along)*smoothstep(.0,.264,max(k,angle.x));
}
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
 float contact=receive();
 color*=1.-vec3(.269,.251,.212)*contact;
 if(abs(pos.w)<.5){
    float bevel=smoothstep(.69,.94,pos.z)*s;
    color=mix(color,vec3(1.,.992,.917),bevel*.55);
 }
 fragColor=vec4(color,1.);
}

