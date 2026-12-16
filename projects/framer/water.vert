#version 430
uniform vec2 shiftClip;
in vec2 coord;
uniform vec3 axis,head,up,eye;
uniform float lens,clock,blend;
uniform vec2 basin,pitch;
uniform int press;
uniform sampler2D currentA,currentB;
out vec3 where;
out vec2 uv;
void main(){
    vec4 cell=mix(texture(currentA,coord),texture(currentB,coord),blend);
    vec2 p=(coord-.5)*basin*vec2(1.,-1.);
    if(press!=0){vec2 rim=abs(coord-.5);p*=1.+10.*smoothstep(.5-3.8*pitch,.5-1.11*pitch,rim);}
    float x=p.x,z=p.y;
    float h=cell.y;
    float u=smoothstep(.00002,.0021,h);
    float wave=.001528*sin(53.42*x+28.61*z-16.69*clock)
              +.000962*sin(-29.51*x+66.17*z-18.21*clock)
              +.000563*sin(143.17*x-21.42*z-26.47*clock);
    float water=cell.x+wave*smoothstep(.0,.016,h)-.0016*(1.-u);
    vec3 loc=vec3(x,water,z);
    where=loc;
    uv=coord;
    vec3 d=loc-eye;
    float range=dot(d,head);
    gl_Position=vec4(dot(d,axis)*lens,dot(d,up)*lens*1.7777778,
                     ((65.+.024)*range-2.*.024*65.)/(65.-.024),range);
    gl_Position.xy+=shiftClip*gl_Position.w;
}
