uniform float look;
uniform sampler2D typeQ;
vec3 panel(vec2 p,float t){
    float a=soft(6.7,7.54,t);
    vec3 col=ink;
    float aa=1.1*1920./size.x;
    for(int i=0;i<3;i++){
        float k=float(i);
        float start=6.46+k*.12;
        float on=ease(start,start+.85,t);
        float hit=pulse(7.24+k*.14,.25,t);
        vec2 center=vec2((k-1.)*208.,0.);
        vec2 q=rotate(p-center,.0*on);
        float r=mix(19.,72.,look);
        float d=rectDist(q,vec2(88.,294.),r);
        vec3 dye=i==0?red:i==1?green:blue;
        vec3 light=i==2?vec3(.113,.148,.247):dye;
        float border=soft(aa,-aa,d);
        vec3 linecolor=i==2?blue*.75:mix(light,vec3(1),.29);
        col+=light*exp(-abs(d)/49.)*.106;
        col=mix(col,light*(1.-q.y*.0003),border);
        col+=line(d+1.5,1.5,aa)*linecolor*.49;
        col+=hit*.048*border;
    }
    return col;
}
vec3 question(vec3 c,vec2 p,float t){
    float onset=ease(6.75,7.85,t);
    if(onset<=0.)return c;
    vec2 loc=p-vec2(324.,0.);
    float row=floor((loc.y+309.)/211.);
    float u=ease(6.75+row*.16,7.61+row*.16,t);
    float oldY=loc.y;
    loc.y-=(1.-u)*221.;
    vec2 st=loc/vec2(1024.,714.)+.5;
    float data=texture(typeQ,st).r;
    float ribbon=sat(.5+(row+1.)*211.-309.-oldY)*sat(.5+(loc.y+309.-row*211.));
    float inside=step(0.,row)*step(row,2.1)*sat((loc.x+499.)/8.);
    return mix(c,ivory,inside*data*ribbon);
}

