#version 430
in vec2 coord;
uniform vec2 direction;
uniform float sweep,radius,clock;
out vec2 uv;
out vec3 where;
out vec3 state;
void main(){
    vec2 p=(coord-.5)*vec2(2.,1.125);
    vec2 across=vec2(-direction.y,direction.x);
    float height=dot(p,across);
    float wall=sweep+.017*height*height;
    float dist=wall-dot(p,direction);
    float arc=max(.0,dist)/radius;
    float r=radius*(1.-min(.47,.0088*arc));
    vec2 orig=p;
    float depth=.0;
    if(dist>.0){
        p+=direction*(dist-r*sin(arc));
        depth=radius-r*cos(arc);
    }
    float eye=3.23;
    float dz=eye-depth;
    where=vec3(p,depth);
    uv=coord;
    state=vec3(arc,height,dist);
    gl_Position=vec4(p.x*eye,-p.y*eye*1.7777778,.44*dz-.983,dz);
}
