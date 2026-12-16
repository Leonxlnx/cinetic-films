/* The two stems in yellow are the two lit subpixels. The third, unlit
   aperture slips out from behind them. Shared hinges and real projected
   thickness fold the three into the purple Mind Map icon. */
uniform sampler2D official;
uniform sampler2D feature;
uniform float lockup;
uniform float cadence;
const vec3 purple=vec3(.569,.184,.91);
const vec3 soot=vec3(.1255,.1294,.1412);
const vec3 night=vec3(.067,.098,.184);
const float lastLens=.964*1.052*.949;
vec3 wording(vec2 q,float t,float aa){
    float unlock=ease(54.294,55.32,t);
    float fly=ease(54.28,55.29,t);
    vec2 p=q/lastLens;
    float signX=p.x<-78.?1.:-1.;
    p.x+=signX*fly*(1092.+q.y*.103);
    p.y+=signX*fly*(296.-.68*fly*q.x);
    p.y*=1.+.26*unlock;
    float keep=signX>.5?-211.-p.x:p.x-63.;
    float d=min(letter(p),keep);
    return mix(ink,gold,soft(-aa/lastLens,aa/lastLens,d));
}
vec3 glass(vec3 col,vec2 q,float t,float aa){
    if(t>55.917)return col;
    for(int j=2;j>=0;j--){
        float k=float(j);
        float delay=.073*k;
        float burst=ease(54.401+delay,55.734+delay,t);
        float reveal=soft(54.627+delay,55.22+delay,t);
        float split=ease(54.38+delay,55.34+delay,t);
        float strike=0.;
        if(cadence>.5){
            float contact=54.895+.472*k;
            burst=ease(54.32+.31*k,55.68+.053*k,t);
            strike=j==2?0.:pulse(contact,.18,t);
            split=j==2?1.:soft(contact-.246,contact+.081,t);
            // The dark blue cell never emits yellow.
            reveal=soft(55.216,55.628,t);
        }
        float kick=sin(pi*burst);
        vec2 start=vec2(j==0?-143.96:-4.98,-49.25)*lastLens;
        vec2 end=vec2((k-1.)*210.,0.);
        vec2 origin=mix(start,end,burst);
        origin.y-=kick*(164.-k*158.);
        // The foot of the tilted l clears the still-yellow second stroke.
        if(j==0)origin.x-=30.*kick;
        origin.y+=strike*(j==0?-31.:54.);
        vec2 halfsize=mix(vec2(55.68,186.72)*lastLens,vec2(88.,294.),burst);
        halfsize*=vec2(1.+.096*strike,1.-.071*strike);
        vec2 p=rotate(q-origin,.28*(k-1.)*kick);
        float box=rectDist(p,halfsize,mix(1.,72.,burst));
        float old=-letter((q-start)/lastLens+start/lastLens)*lastLens;
        old=max(old,max(abs(p.x)-66.,abs(p.y)-202.));
        float d=mix(old,box,soft(54.2,54.465,t));
        float surface=soft(aa,-aa,d);
        vec3 hue=j==0?red:j==1?green:night;
        float shine=.25+.75*exp(-abs(p.y+154.)/239.);
        float edge=exp(-abs(d)*.11);
        vec3 dye=mix(gold,hue,split);
        dye+=split*(.051*edge+.059*shine);
        float opacity=j==2?reveal:1.;
        col=mix(col,dye,surface*opacity);
        col+=opacity*split*edge*(j==2?.025:.097)*hue;
    }
    return col;
}
vec3 printTitle(vec3 color,vec2 q,float t,float aa){
    float on=ease(57.812,59.648,t);
    float reveal=ease(58.41,59.878,t);
    if(on<=0.)return color;
    float badgeY=mix(-95.,-175.,lockup);
    float badgeW=mix(1110.,944.,lockup);
    float growth=1.+.081*(1.-reveal);
    vec2 logoSize=vec2(badgeW,badgeW*69./527.)*growth;
    vec2 logoUV=(q-vec2(0.,badgeY-170.*(1.-reveal)))/logoSize+.5;
    float alpha=soft(.5+aa/logoSize.y,.5-aa/logoSize.y,abs(logoUV.y-.5));
    alpha*=soft(.5+aa/logoSize.x,.5-aa/logoSize.x,abs(logoUV.x-.5));
    vec3 id=texture(official,logoUV).rgb;
    float fade=soft(58.57,59.40,t);
    color=mix(color,id,alpha*fade);
    vec2 w=q-vec2(mix(64.,95.,lockup),132.);
    w/=1.+.74*lockup;
    float x=(w.x+310.)/630.;
    float u=ease(58.164+.56*x,59.217+.56*x,t);
    vec2 loc=w;
    loc.y-=138.*(1.-u);
    loc.y+=18.*sin(pi*u);
    loc.x-=85.*(1.-u);
    vec2 uv=loc/vec2(720.,184.)+.5;
    float type=texture(feature,uv).r;
    float open=soft(.0,.394,u);
    return mix(color,soot,open*type);
}
vec3 hinge(float k,float w,float bend,float flex,float lean){
    float x=k-1.5;
    float phase=mod(k,2.)-.5;
    float z=(phase*bend+x*lean)*.48;
    float proj=1./(1.-z*.275);
    float y=(.00833-phase*.3083)*flex+.36*z;
    float wall=mix(1.4,1.39167-.00834*mod(k,2.),flex);
    return vec3(x*w,y,wall)*proj;
}
float segment(vec2 q,vec2 a,vec2 b){
    vec2 v=b-a;
    vec2 p=q-a;
    return length(p-v*sat(dot(p,v)/dot(v,v)));
}
vec3 folded(vec3 color,vec2 q,float t,float aa){
    if(t<55.75)return color;
    float open=ease(55.836,56.926,t);
    float travel=ease(56.424,58.994,t);
    float shut=ease(57.038,58.818,t);
    float near=sin(pi*travel);
    float expansion=pulse(56.915,.52,t);
    float settle=1.-shut;
    float flex=ease(55.809,56.863,t);
    float pivot=ease(56.882,58.877,t);
    float blade=.276+.69*expansion;
    float omega=4.64*(t-56.18);
    float angle=(.535*open*cos(omega*.725)+.564*near)*settle;
    float bend=flex*settle*(.38+1.236*sin(omega));
    float lean=flex*settle*(.13+.47*cos(omega));
    float shrink=mix(1.,1.62,lockup);
    float steps=1.04-.043*open+.09*expansion;
    float push=sin(pi*pivot);
    float width=mix(108.,735.,open)*steps;
    float scale=mix(mix(210.,width,open),29.25*shrink,shut);
    vec2 finish=vec2(mix(-327.,-535.,lockup),133.);
    vec2 center=mix(vec2(0.),finish,pivot);
    center+=push*vec2(-290.,-190.);
    vec2 p=rotate(q-center,angle)/scale;
    float edge=aa/scale;
    vec3 h0=hinge(0.,1.,bend,flex,lean);
    vec3 h1=hinge(1.,1.,bend,flex,lean);
    vec3 h2=hinge(2.,1.,bend,flex,lean);
    vec3 h3=hinge(3.,1.,bend,flex,lean);
    float idx=p.x<h1.x?0.:p.x<h2.x?1.:2.;
    vec3 l=idx==0.?h0:idx==1.?h1:h2;
    vec3 r=idx==0.?h1:idx==1.?h2:h3;
    float c=(p.x-l.x)/(r.x-l.x);
    float x1=mix(.41905,.5,soft(55.91,56.4,t));
    float x2=abs(c-.5)-x1;
    vec3 rail=mix(l,r,c);
    float y=p.y-rail.y;
    float y2=abs(y)-rail.z;
    vec2 e=vec2(x2,y2);
    float r0=mix(.343,.004,soft(55.86,56.351,t));
    float delta=length(max(e+r0,vec2(0.)))+min(max(e.x,e.y)+r0,0.)-r0;
    vec2 bottom0=vec2(l.x,l.y+l.z);
    vec2 bottom1=vec2(r.x,r.y+r.z);
    vec2 top0=vec2(l.x,l.y-l.z);
    vec2 top1=vec2(r.x,r.y-r.z);
    float d=min(segment(p,bottom0,bottom1),segment(p,top0,top1));
    float dl=segment(p,top0,bottom0);
    float dr=segment(p,top1,bottom1);
    float border=min(d,min(idx==0.?dl:4.,idx==2.?dr:4.));
    float crease=min(idx==0.?4.:dl,idx==2.?4.:dr);
    float z=mix(.012,.1583,pivot);
    float rim=min(border-z,crease-z*.7368);
    float inkLine=soft(edge,-edge,rim)*soft(56.01,56.499,t);
    float fade=soft(56.119,56.97,t);
    float flip=soft(55.823,56.267,t);
    vec3 tint=idx==0.?red:idx==1.?green:night;
    vec3 mapColor=idx==0.?vec3(.977,.878,1.):idx==1.?vec3(.816,.878,1.):vec3(.753,1.,.876);
    float glare=sat(.84-.29*bend*(mod(idx,2.)*2.-1.)+.18*c);
    float shade=exp(-abs(crease)*6.)*.29;
    float sheen=exp(-abs(c-.52)*4.);
    mapColor*=.77+.258*glare-shade+.032*sheen;
    vec3 paperEdge=mix(tint,mapColor,fade);
    paperEdge=mix(paperEdge,vec3(1),soft(57.41,58.65,t));
    float coverage=soft(edge,-edge,delta);
    vec3 lit=mix(paperEdge,purple,inkLine);
    float visible=max(coverage,inkLine);
    float shadow=exp(-abs(delta)*8.)*.25*expansion;
    // Retire the entire illuminated layer, including the halo beyond the edge.
    if(t<=55.917){
        vec3 first=mix(ink*(1.-shadow),lit,visible);
        return mix(color,first,soft(55.753,55.917,t));
    }
    return mix(color*(1.-shadow),lit,visible);
}
void main(){
    float t=time;
    float magnify=1.+.046*ease(58.585,60.125,t)-.046*ease(60.125,63.194,t);
    vec2 q=paper()/magnify;
    float aa=.84*(1920./size.x)/magnify;
    vec3 bg=ink;
    if(t<55.91)bg=wording(q,t,aa);
    bg=glass(bg,q,t,aa);
    // When the fold covers the gate, change the deep-black optical stage
    // to the clean white of the launch surface behind it.
    bg=mix(bg,vec3(1),ease(56.61,57.27,t));
    bg=printTitle(bg,q,t,aa);
    bg=folded(bg,q,t,aa);
    expose(bg);
}

