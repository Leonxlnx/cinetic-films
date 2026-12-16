uniform sampler2D behind;
uniform float reveal;
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    vec3 field=vec3(.959,.962,.982);
    field-=.069*gauss((p+vec2(614.,-455.))/vec2(430.,379.))*vec3(.819,.91,.32);
    field+=.045*gauss(p/vec2(711.,478.));
    float c=f+p.y*.014;
    float sleep=ss(1484.,1507.,c);
    vec3 graphite=vec3(.071,.071,.071);
    vec3 air=vec3(.49,.74,.98)*bell(c-1495.,8.34);
    field=mix(field,graphite,sleep);
    field=mix(field,field*air,.71*bell(c-1494.,6.24));
    if(reveal>.0){
        float q=f+p.y*.009-p.x*.0046;
        float t=sm(1491.,1510.,q);
        vec3 ink=textureLod(behind,st,.0).rgb;
        field=mix(field,ink,t);
    }
    fragColor=vec4(field,1.);
}
