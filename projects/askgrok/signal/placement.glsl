in vec3 axes;
in vec4 cues;
in vec4 params;
in vec3 front;
uniform sampler2D jobs;
#include <horizon>
vec3 tag(int ix){
    if(ix==0)return vec3(.205,.456,.974);
    if(ix==1)return vec3(.098,.603,.493);
    if(ix==2)return vec3(.497,.281,.94);
    if(ix==3)return vec3(.858,.29,.492);
    if(ix==4)return vec3(.02,.55,.872);
    return vec3(.668,.497,.217);
}
float jobInk(vec2 p,float mips){
    return textureLod(jobs,p/vec2(512.,672.),mips).r;
}
vec4 contact(vec2 p,float f,float aa,float blur){
    float z=params.w;
    float halfW=z*.5;
    float shape=cues.z;
    float after=ss(704.,721.,f);
    float hide=ss(701.,707.,f);
    float amnt=max(.0,cues.x);
    float j=cues.y;
    float duplicate=abs(j-2.5)<.51?1.:0.;
    float collapse=ss(681.,703.,f);
    float relight=bell(f-702.,4.)*duplicate;
    int index=int(round(params.z));
    vec3 dye=tag(index);
    float dull=max(.0,-cues.x);
    float focus=max(.0,amnt);
    float stroke=ss(622.,639.,f-1.6*j-.027*p.x)*ss(704.,690.,f)*duplicate;
    float slide=ss(721.,732.,f);
    float bright=ss(691.,709.,f);
    vec2 shift=vec2(220.,0.);
    float k=1.+.38*after;
    float slideIn=sm(699.,716.,f)*duplicate;
    float printSize=26.4*k+1.;
    float leftEdge=mix(-halfW+12.,-220.-printSize,slideIn);
    float rightEdge=mix(halfW-12.,-220.+printSize,slideIn);
    vec2 dim=vec2((rightEdge-leftEdge)*.5,mix(axes.z*.5,printSize,slideIn));
    vec2 surfacePoint=p-vec2((leftEdge+rightEdge)*.5,0.);
    float edge=aa+params.y*.81;
    float foot=mix(28.,min(dim.x,dim.y),slideIn);
    float d=rr(surfacePoint,dim,foot);
    float contour=cover(d,edge);
    float a=ss(-7.,-4.,-edge);
    vec2 m=vec2(.0,5.+blur*.7+amnt*2.);
    float sh=rr(surfacePoint-m,dim,foot);
    float shadow=(.122*airy(max(.0,sh),10.+4.*dull+2.*blur)
                  +.059*airy(max(.0,sh+3.),3.8))*ss(35.,27.,abs(p.y)-dim.y);
    vec2 text=p+vec2(164.,0.);
    vec2 person=p+shift;
    float wave=curve(625.,668.,f-1.71*(j-2.17),1.54);
    float spec=bell(p.x+303.-594.*wave,57.)*duplicate*win(627.,637.,669.,678.,f);
    float touch=ss(628.,660.,f-2.*j);
    float shine=.851*spec+.348*stroke;
    vec3 surface=vec3(.994,.995,1.)-.015*dull;
    surface-=.084*(1.-dye)*focus;
    surface+=.03*vec3(.463,.668,1.)*bell(p.y+27.,6.);
    surface+=.036*dot(front.xy,vec2(-1.,1.));
    // The pair is linked by a single moving soft highlight. No extra badge or callout.
    float outline=max(.84+.9*stroke,aa*.79);
    float edgeink=cover(abs(d+outline)-outline,edge);
    vec3 line=mix(vec3(.71,.726,.766),dye*vec3(1.,.98,1.),focus*.71+stroke*.28);
    surface=mix(surface,line,edgeink*(.4+.55*stroke));
    float ml=log2(max(.99,4.*aa+2.35*blur));
    float mName=jobInk(text+vec2(86.,32.+64.*float(index)),ml)*cover(sdBox(text-vec2(132.,0.),vec2(153.,29.)),1.6);
    vec2 seal=p-vec2(rightEdge-(halfW-12.-217.),0.);
    float shade=jobInk(seal+vec2(470.,32.),ml)*cover(sdBox(seal,vec2(24.,23.)),1.)*ss(.192,.02,slideIn);
    vec3 black=vec3(.104,.108,.13)+vec3(.01,.0,.035)*focus;
    surface=mix(surface,black,mName*(1.-hide)*ss(7.,23.,rightEdge-p.x));
    surface=mix(surface,mix(vec3(.548,.552,.617),.81*dye,.931*stroke),shade*(1.-after));
    surface+=.217*dye*spec*airy(d,2.)+.213*spec*bell(p.y+33.,9.);
    float wash=mix(ss(702.,719.,f+.018*p.x),ss(711.,717.,f),duplicate);
    contour*=1.-wash;
    shadow*=1.-wash;
    vec3 col=surface*contour+vec3(.143,.126,.246)*shadow*(1.-contour);
    float alpha=contour+shadow*(1.-contour);
    float flare=(.125*stroke+.317*spec+.301*relight)*airy(d,11.);
    col+=.4*dye*flare;
    alpha+=(1.-alpha)*flare*.53;
    vec2 center=person/k;
    float badge=length(center)-26.4;
    float ring=cover(badge,edge/k);
    vec3 field=dye*(.968-.084*center.y/25.);
    field+=.021*airy(badge+2.,2.);
    field+=.188*spec*bell(length(person)-20.,11.);
    float initials=jobInk(center+vec2(32.,32.+64.*float(index)),ml)*cover(badge,1.3);
    field=mix(field,vec3(1.),initials*(1.-slide));
    field+=.121*dye*relight+.071*relight;
    col=mix(col,field,ring);
    alpha=mix(alpha,1.,ring);
    return vec4(col,alpha);
}
vec4 poster(vec2 p,float f,float aa,float blur){
    float y=axes.z;
    float width=params.w;
    float w=642.;
    float t=cues.z;
    vec2 q=p+vec2(w*(cues.y-.5),0.);
    vec2 scale=vec2(w*.5,y*.5);
    float outline=rr(q,scale,29.);
    float nearEdge=abs(p.x)-width*.5;
    float sub=ss(.84,.9999,t);
    float alpha=cover(outline,aa+blur)*mix(cover(nearEdge,aa+blur),cover(nearEdge-.51*aa,.27*aa),sub);
    if(nearEdge>4.5+blur)return vec4(.0);
    // Keep a single contiguous print as its parts lock. The optical finish comes from the same
    // art that the user sent. Filaments on the horizon are redrawn, not upscaled.
    float depth=ss(634.,673.,f);
    float ml=log2(max(.99,3.8*aa+2.1*blur));
    vec2 art=q;
    vec3 bg=horizon(art/2.,f-258.,ml);
    bg+=.035*gauss((art+vec2(77.,77.))/vec2(219.,29.))*vec3(.5,.8,1.);
    vec2 title=q+vec2(.0,46.);
    vec2 time=q+vec2(.0,-23.);
    float label=jobInk(title+vec2(256.,566.),ml)*cover(sdBox(title,vec2(228.,44.)),1.);
    float date=jobInk(time+vec2(256.,637.),ml)*cover(sdBox(time,vec2(192.,27.)),1.);
    bg=mix(bg,one,label);
    bg=mix(bg,vec3(.83,.96,1.),date);
    bg*=.8+.2*front.z;
    float spec=bell(t-.78,.125);
    bg+=.47*vec3(.47,.66,.97)*spec+.31*ice*airy(nearEdge,1.72)*(1.-sub);
    bg+=.18*vec3(.48,.77,1.)*airy(outline,2.1);
    float gateLight=ss(596.,610.,f);
    float moving=bell(q.x/234.+q.y*.0017+2.1-4.2*ss(600.,634.,f),.21);
    bg+=.09*moving*ice;
    if(blur>1.)bg=mix(bg,vec3(.25,.36,.606),.43*ss(1.,4.,blur));
    return vec4(bg*alpha,alpha);
}
void main(){
    vec2 p=(st-.5)*vec2(params.w,axes.z);
    float blur=params.y;
    float aa=.76*axes.y*1080./size.y;
    if(params.x<.0003)discard;
    vec4 result;
    if(cues.w<.5)result=contact(p,frame,aa,blur);
    else result=poster(p,frame,aa,blur);
    fragColor=result*params.x;
}
