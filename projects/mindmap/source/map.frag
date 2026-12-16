uniform sampler2D graphType;
uniform sampler2D mouse;
const vec3 lilac=vec3(.828,.838,.990);
const vec3 steel=vec3(.738,.824,.901);
const vec3 spearmint=vec3(.646,.887,.826);
const vec3 wire=vec3(.627,.627,.922);
const vec3 textInk=vec3(.104,.110,.116);
const float middleX=385.;
const float arrowX=middleX+201.696+26.;
const float leafX=864.;
float graphText(vec2 p,float k){
    vec2 uv=vec2(p.x+150.,p.y+40.+80.*k)/vec2(300.,560.);
    float mask=step(abs(p.x),130.)*step(abs(p.y),32.);
    return texture(graphType,uv).r*mask;
}
float lineTo(vec2 a,vec2 b,vec2 p){
    vec2 l=b-a,q=p-a;
    return length(q-l*sat(dot(l,q)/dot(l,l)));
}
float chevron(vec2 p,float k){
    p.x*=k;
    p.y=abs(p.y);
    return lineTo(vec2(-4.3,5.7),vec2(5.,0.),p);
}
vec3 node(vec3 color,vec2 p,float w,float id,vec3 tone,float aa,float start,float press){
    float bump=1.-.044*press;
    vec2 q=(p-vec2(w*.5,0.))/bump;
    bool root=id<.1;
    float width=root?mix(88.,w*.5,start):w*.5;
    float h=root?mix(2.,37.,start):37.;
    if(abs(q.x)>163. || abs(q.y)>95.)return color;
    float d=rectDist(q,vec2(width,h),min(10.,h));
    float inner=soft(aa,-aa,d);
    float dark=.136*press*exp(-abs(d)*.15);
    color*=1.-dark;
    vec3 fill=mix(tone,vec3(.682,1.,.809),press);
    color=mix(color,fill,inner*start);
    float glyph=graphText(q,id);
    color=mix(color,textInk,glyph*(root?1.:start));
    return color;
}
vec3 dotMark(vec3 color,vec2 p,vec3 paper,float aa,float u,float side,float press){
    float r=15.6*(1.-.17*press)*u;
    vec3 dye=mix(paper,vec3(.548,.873,1.),press*.56);
    float d=length(p)-r;
    float on=soft(aa,-aa,d);
    vec3 ink=mix(dye,textInk,soft(1.37+aa,1.37-aa,chevron(p,side)));
    return mix(color,ink,on*u);
}
float curve(vec2 p,float delta,float w,float aa,float duration){
    float f=sat(p.x/w);
    float unit=f*f*(3.-2.*f);
    float tangent=delta*6.*f*(1.-f)/w;
    float perp=abs(p.y-delta*unit)*inversesqrt(1.+tangent*tangent);
    float edge=max(-p.x,p.x-w*duration);
    return soft(aa+1.245,1.245-aa,max(perp,edge+1.23));
}
vec3 tree(vec3 color,vec2 p,float aa,float t,float focus){
    float produce=ease(21.931,22.545,t);
    float reveal=ease(22.28,22.83,t);
    float entry=soft(22.18,23.15,t);
    for(int j=0;j<3;j++){
        float ord=float(j);
        float y=(ord-1.)*119.;
        float s=ease(22.84+ord*.081,24.26+ord*.081,t);
        float open=soft(23.9+ord*.115,24.41+ord*.115,t);
        float w=ord<.5?119.776:ord<1.5?201.696:224.48;
        float flick=pulse(23.78+ord*.069,.43,t);
        vec2 shift=vec2(0.,-.35*flick*y);
        float link=curve(p-vec2(132.,0.),y+shift.y,middleX-132.-7.,aa,s);
        color=mix(color,wire,link*entry);
        if(open>.0){
            vec2 k=p-vec2(middleX,y)-shift;
            color=node(color,k,w,1.+ord,steel,aa,open,0.);
            float ico=ease(24.146+ord*.094,24.59+ord*.094,t);
            float hover=ord==1.?pulse(27.476,.218,t):0.;
            float side=ord==1.?mix(1.,-1.,ease(27.5,27.76,t)):1.;
            color=dotMark(color,k-vec2(w+26.,0.),steel,aa,ico,side,hover);
        }
    }
    color=node(color,p+vec2(111.664,0.),223.328,0.,lilac,aa,produce,0.);
    color=dotMark(color,p-vec2(137.664,0.),lilac,aa,reveal,-1.,0.);
    if(t>27.49){
        vec2 pivot=vec2(arrowX,0.);
        float launch=ease(27.49,28.11,t);
        for(int j=0;j<3;j++){
            float id=float(j);
            float h=(id-1.)*119.;
            float u=ease(27.54+id*.103,29.23+id*.103,t);
            float show=ease(28.84+id*.125,29.52+id*.125,t);
            float delta=pulse(28.55,.56,t);
            float bend=h*(1.+.38*delta);
            float width=leafX-arrowX;
            float link=curve(p-pivot-vec2(15.,0.),bend,width-22.,aa,u);
            float swept=p.x-arrowX-15.;
            float phase=sat(swept/(width-22.));
            float arc=6.*phase*(1.-phase)*bend/(width-22.);
            float divergence=(p.y-bend*phase*phase*(3.-2.*phase))*inversesqrt(1.+arc*arc);
            float light=soft(27.75,28.28,t)*soft(29.48,28.88,t);
            float stripe=soft(.0,.08,phase)*soft(1.,.77,phase);
            vec3 tint=id==0.?gold:id==1.?vec3(.113,.858,.878):vec3(.889,.176,.814);
            float reach=phase-ease(27.75,29.24,t);
            float blaze=light*pulse(.0,.34,reach)*step(.0,swept)*soft(u+.04,u-.07,phase);
            float arcL=abs(divergence);
            float ghost=1.-soft(.18-aa,.18+aa,abs(arcL-(2.36+3.26*stripe)));
            float pen=.72*(1.-soft(.38-aa,.38+aa,abs(arcL-(1.63+1.12*stripe))));
            color=mix(color,mix(wire,tint,.8),max(ghost,pen)*blaze);
            color=mix(color,mix(wire,tint,blaze*.91),link);
            float w=id==0.?130.848:id==1.?113.472:167.456;
            float tap=id==0.?pulse(32.672,.317,t):0.;
            if(show>0.)color=node(color,p-vec2(leafX,bend),w,4.+id,spearmint,aa,show,tap);
        }
    }
    return color;
}
void main(){
    float t=time;
    float a=ease(22.46,24.81,t);
    float b=ease(25.57,27.21,t);
    float c=ease(27.35,28.10,t);
    float d=ease(28.03,29.94,t);
    float e=ease(30.87,32.53,t);
    float f=ease(32.72,33.78,t);
    float zoom=mix(6.97,2.09,a);
    zoom=mix(zoom,6.97,b);
    zoom=mix(zoom,41.,c);
    zoom=mix(zoom,2.63,d);
    zoom=mix(zoom,2.75,e);
    zoom=mix(zoom,8.48,f);
    float rightward=soft(22.13,22.871,t);
    float track=mix(0.,max(25.,min(279.,867./zoom-118.)),rightward);
    vec2 aim=vec2(mix(track,506.7,b),0.);
    aim=mix(aim,vec2(arrowX+7.,0.),ease(27.35,27.95,t));
    aim=mix(aim,vec2(708.,0.),d);
    aim=mix(aim,vec2(708.7,-.6),e);
    aim=mix(aim,vec2(929.424,-119.),f);
    vec2 q=paper();
    vec2 p=q/zoom+aim;
    float aa=.815*(1920./size.x)/zoom;
    vec3 col=tree(vec3(1),p,aa,t,1.);
    float hold=soft(25.18,26.451,t)*soft(27.714,27.526,t);
    float hover=soft(30.12,30.826,t)*soft(33.212,32.755,t);
    vec2 point=mix(vec2(205.,247.),vec2(arrowX-.8,1.27),ease(25.27,27.283,t));
    point+=pulse(26.42,.37,t)*vec2(44.,-36.);
    if(t>29.)point=mix(vec2(644.,218.),vec2(945.,-111.),ease(30.21,32.49,t))+vec2(39.,7.)*pulse(31.52,.42,t);
    float pressure=pulse(27.48,.152,t)+pulse(32.68,.183,t);
    float scale=(1.-pressure*.16)*(.245+.48/zoom);
    vec4 ptr=texture(mouse,((p-point)/scale+vec2(22.,20.))/vec2(86.,110.));
    col=over(col,ptr*(hover+hold));
    expose(col);
}

