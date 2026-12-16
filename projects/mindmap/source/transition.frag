uniform sampler2D left;
uniform sampler2D middle;
uniform sampler2D right;
uniform sampler2D outputLink;
uniform sampler2D focusIcon;
uniform sampler2D targetMark;
uniform sampler2D launchHead;
uniform sampler2D mouse;
vec3 backdrop(vec2 p,float t){
    vec3 a=mix(vec3(.806,.859,1.),vec3(.727,1.,.809),soft(-413.,1034.,p.y+.27*p.x+310.*sin(t*.72)));
    float k=.45+.21*sin(.0037*p.x+.54*t)*sin(.0041*p.y+.4*t);
    return mix(vec3(1),a,k);
}
vec3 window(vec3 c,sampler2D ref,vec2 p,vec2 dims, vec2 uv){
    float d=rectDist(p-dims*.5,dims*.5,19.);
    float shade=rectDist(p-dims*.5-vec2(0.,8.),dims*.5,19.);
    float w=max(.075,.73*fwidth(d));
    vec3 panel=mix(vec3(1),texture(ref,uv).rgb,soft(1.,.994,uv.y));
    c*=1.-.21*exp(-abs(shade)*.064);
    return mix(c,panel,soft(w,-w,d));
}
vec3 portal(vec3 color,vec2 q,float t){
    float u=ease(9.65,10.64,t);
    float v=ease(10.43,11.38,t);
    float z=4.26;
    float aa=.84*1920./size.x;
    float w=soft(10.29,10.68,t);
    vec3 front=ink;
    for(int i=0;i<3;i++){
        float k=float(i);
        float stagger=k*.072;
        float open=ease(9.64+stagger,10.64+stagger,t);
        float fold=ease(10.36+stagger,11.27+stagger,t);
        float roll=open*pi*.5;
        float turn=sin(roll);
        vec2 offset=vec2(208.*(k-1.),0.);
        vec2 end=vec2((30.-198.5)*z,(239.+42.*k-218.)*z);
        vec2 mid=vec2(0.,(k-1.)*382.);
        vec2 pivot=mix(vec2(-508.,0.),vec2(0.),open);
        vec2 pos=mix(pivot+rotate(offset,-roll)*(1.+.84*open),end,fold);
        vec2 local=rotate(q-pos,roll);
        float a=mix(88.,217.,open);
        float b=mix(294.,1520.,open);
        float h=mix(a,7.1*z,fold);
        float tail=mix(b,10.*z,fold);
        float r=mix(mix(72.,0.,open),.4*z,fold);
        float d=rectDist(local,vec2(h,tail),r);
        vec3 dye=i==0?red:i==1?green:blue;
        vec3 light=i==2?mix(vec3(.113,.148,.247),blue,open):dye;
        float outline=soft(aa,-aa,d);
        vec3 linecolor=i==2?blue*.75:mix(light,vec3(1),.29);
        vec3 wrap=light*(1.-local.y*.0003*(1.-open));
        wrap+=line(d+1.5,1.5,aa)*linecolor*.49*(1.-open);
        wrap=mix(wrap,vec3(.55),soft(.49,.99,fold));
        color+=light*exp(-abs(d)/49.)*.106*(1.-open);
        color=mix(color,wrap,outline*soft(1.,.88,fold));
    }
    return color;
}
vec3 desktop(vec2 q,float t){
    float a=ease(12.88,14.33,t);
    float b=ease(14.20,15.87,t);
    float c=ease(17.,18.43,t);
    float e=ease(18.22,19.27,t);
    float f=ease(20.73,21.98,t);
    float zoom=exp(mix(log(4.26),log(1.05),a));
    zoom=mix(zoom,7.716,b);
    zoom=mix(zoom,2.1,c);
    zoom=mix(zoom,4.27,e);
    zoom=mix(zoom,13.12,f);
    vec2 shot=mix(vec2(198.5,218.),vec2(737.,376.),a);
    shot=mix(shot,vec2(1063.5,520.),ease(14.08,15.55,t));
    shot=mix(shot,vec2(1207.,518.),c);
    shot=mix(shot,vec2(1445.,553.5),ease(18.,19.17,t));
    shot=mix(shot,vec2(1426.4305,560.),f);
    vec2 p=q/zoom+shot;
    vec3 base=backdrop(p-vec2(824.,471.),t);
    // Ease the center pane into place before the Studio seam reaches frame.
    float settle=1.-a;
    vec2 p1=p-vec2(415.+settle*settle*settle*190.,0.);
    vec2 p2=p-vec2(1246.,0.);
    if(p.y<0.)base=over(base,texture(launchHead,(p-vec2(0.,-90.))/vec2(1643.,85.)));
    base=window(base,left,p,vec2(397.,990.),p/vec2(397.,398.));
    base=window(base,middle,p1,vec2(812.,990.),p1/vec2(812.,962.));
    base=window(base,right,p2,vec2(397.,990.),p2/vec2(397.,650.));
    if(t>17.31){
        vec2 local=p2-vec2(0.,529.);
        vec2 uv=local/vec2(397.,84.);
        float sweep=soft(.0,.13,ease(17.68,19.,t)*1.24-uv.x);
        vec4 link=texture(outputLink,uv);
        base=over(base,link*sweep);
    }
    float down1=pulse(16.74,.19,t);
    float contact=soft(.3,-.3,rectDist(p-vec2(1063.5,520.),vec2(116.,17.65),17.65));
    base=mix(base,vec3(.698,.532,1.),contact*down1*.25);
    if(t>14.12){
        vec2 point=mix(vec2(793.,787.),vec2(1078.,529.),ease(14.56,16.56,t));
        point+=vec2(38.,-33.)*pulse(15.7,.35,t);
        point=mix(point,vec2(1289.,568.),ease(17.28,20.36,t));
        point+=vec2(-43.,65.)*pulse(19.14,.59,t);
        float press=pulse(16.74,.123,t)+pulse(20.497,.123,t);
        float scale=(1.-press*.17)*(.21+.53/zoom);
        vec4 ptr=texture(mouse,((p-point)/scale+vec2(22.,20.))/vec2(86.,110.));
        base=over(base,ptr*soft(14.24,15.13,t)*soft(21.22,20.67,t));
    }
    float savedCue=pulse(20.497,.251,t);
    float hit=soft(1.,-.7,rectDist(p-vec2(1445.,570.),vec2(197.,38.),6.));
    base=mix(base,vec3(.602,.775,1.),.3*savedCue*hit);
    vec2 focus=p-vec2(1426.4305,560.);
    float isolate=soft(21.,21.65,t);
    float focusMask=soft(.03,-.03,rectDist(focus,vec2(49.84,11.),1.));
    base=mix(base,vec3(1),isolate*(1.-focusMask));
    base=carriedTitle(base,focus,q,focusMask,isolate,t);
    if(negative>.5)return blackfold(base,q,shot,zoom,t);
    return folds(base,q,shot,zoom,t);
}
void main(){
    vec2 q=paper();
    float from=soft(10.536,10.692,time);
    vec3 base=ink;
    if(time<10.692){
        float turn=ease(9.64,10.337,time);
        vec2 slide=q-vec2(1350.*turn,0.);
        base=question(base,slide,time);
    }
    if(from>0.)base=mix(base,desktop(q,time),from);
    if(time<11.63)base=portal(base,q,time);
    expose(base);
}

