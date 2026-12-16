// A window cut into the same aluminium surface used at the head of the film.
// Subdivide the light across the rim. Stay on the exact native profile contours.
#include <brand>
uniform sampler2D crest;
uniform sampler2D words;
struct Badge {
    int id; vec2 mid; float dia; vec3 n; vec3 u; vec3 v; float relief;
};
Badge mount(int side,float f,float sx,float size0,float width,float depth0,float motion,float yaw,float pitch,float roll){
    int id=side==0?1:(side==-1?4:13);
    vec3 n=vec3(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch));
    vec3 u=vec3(cos(yaw),.0,-sin(yaw));
    vec3 v=cross(n,u);
    vec3 a=u*cos(roll)+v*sin(roll);
    vec3 b=cross(n,a);
    vec2 center=vec2(sx+float(side)*width,.0);
    return Badge(id,center,size0,n,a,b,depth0);
}
vec2 atPlate(Badge a,vec2 film,out vec2 travel){
    vec3 eye=vec3(-a.mid,1913.)/a.dia;
    vec3 ray=vec3(film,-1913.);
    vec3 point=eye-ray*(dot(eye,a.n)/dot(a.n,ray));
    travel=vec2(dot(ray,a.u),dot(ray,a.v))/dot(ray,a.n);
    return vec2(dot(point,a.u),dot(point,a.v));
}
float outer(vec2 pt,int id){
    if(id==1)return length(pt)-.5;
    return branding(pt,id).x+length(pt-clamp(pt,vec2(-.61),vec2(.61)));
}
float border(vec2 pt,int id,float bore){
    vec2 d=branding(pt,id);
    if(id==1)d.x=length(pt)-.5;
    return mix(d.x,max(d.x,-d.y),bore);
}
float aoCorner(Badge a,vec2 screen,float f,float lift){
    if(a.dia<.01)return .0;
    vec2 screenP=screen-a.mid;
    if(max(abs(screenP.x),abs(screenP.y))>1.3*a.dia)return .0;
    vec2 slope;
    vec2 pt=atPlate(a,screen,slope);
    float d1=outer(pt+vec2(.031,-.108),a.id);
    float d2=outer(pt+vec2(.013,-.043),a.id);
    float contact=.122*exp(-max(.0,d2)*24.)+.169*exp(-max(.0,d1)*8.53);
    return contact*lift*ss(1.3,.87,max(abs(screenP.x),abs(screenP.y))/a.dia);
}
vec3 skybox(vec3 r,float f,vec2 q,vec3 ink){
    float a=atan(r.x,r.z);
    float b=asin(clamp(r.y,-1.,1.));
    float l=a+.237*b+.4*q.x+.096*q.y;
    float sec=(f-2419.)/60.;
    float drift=.548+1.6*sec;
    float key=bell(l+1.41-.638*drift,.186);
    float panel=bell(l-.54-.147*drift,.28);
    float tip=bell(l-.12+.713*drift,.091);
    float flank=bell(a+.189+q.x*.26,.094);
    float glint=bell(b+.36,.161)*(.03+.59*panel);
    vec3 bright=vec3(.817,.903,1.)*key+vec3(.875,.96,1.)*panel;
    vec3 mid=.512*ink*(.65+.37*sq(r.y));
    return mid+bright+.56*tip+.24*flank+.759*glint;
}
vec3 renderBadge(Badge a,vec2 film,float f,vec3 paper,vec3 col,float bore,float foil,float opacity,float blur){
    if(a.dia<1.6||opacity<=.001)return col;
    vec2 local=film-a.mid;
    if(max(abs(local.x),abs(local.y))>.79*a.dia+blur*3.)return col;
    vec2 ray;
    vec2 p=atPlate(a,film,ray);
    float rate=1080./size.y;
    float aa=(.754*rate+blur)/a.dia;
    float d=border(p,a.id,bore);
    float nearEdge=d;
    float pupils=branding(p,a.id).y;
    float bevel=.017;
    float t=.0;
    vec2 q=p;
    // The local perspective ray hits a shallow rounded extrusion. The x and y
    // derivatives are taken from the signed-distance atlas at its native spacing.
    float hi=.0;
    if(d>-bevel-2.*aa&&a.relief>.002){
        float speed=length(ray);
        float radius=a.relief;
        float nearest=.0;
        for(int i=0;i<11;i++){
            float dz=radius*float(i)*.1;
            float di=border(p-ray*dz,a.id,bore);
            float lip=bevel-min(bevel,dz);
            float dc=di+bevel-sqrt(max(.0,bevel*bevel-lip*lip));
            if(dc<nearEdge){nearEdge=dc;nearest=dz;}
            if(dc<=.0)break;
            t=dz;
        }
        t=nearest;
        q=p-ray*t;
        hi=min(a.relief,nearest);
    }
    float mask=cover(nearEdge,aa)*opacity;
    if(mask<.001)return col;
    vec3 ink=texelFetch(pigment,ivec2(a.id,0),0).rgb;
    float soften0=ss(2545.,2566.,f);
    vec3 finalInk=vec3(.032,.035,.038);
    float inlay=cover(pupils,aa);
    float v=.99-.171*p.y-.067*sq(p.x);
    vec3 body=ink*v;
    float orb=ss(2420.,2441.,f);
    float light=dot(p,vec2(.95,.239));
    float stripe=-.68+1.389*ss(2416.,2456.,f);
    body+=vec3(.167,.162,.161)*bell(light-stripe,.132)*(.14+.86*(1.-orb));
    body+=.083*(one-ink)*gauss((p+vec2(.11,.23))/vec2(.32,.276));
    vec3 n=a.n;
    float eps=.0028;
    float edgeLight=ss(-bevel*1.41,.006,nearEdge);
    if(d>-.064&&f<2566.){
        vec2 g=vec2(border(q+vec2(eps,0.),a.id,bore)-border(q-vec2(eps,0.),a.id,bore),
                    border(q+vec2(0.,eps),a.id,bore)-border(q-vec2(0.,eps),a.id,bore));
        vec3 side=normalize(a.u*g.x+a.v*g.y+vec3(3.e-9));
        float angle=HPI*ss(-bevel,.005,d+.48*hi);
        n=normalize(n*cos(angle)+side*sin(angle));
        vec3 r=reflect(normalize(vec3(film,-1913.)),n);
        vec3 env=skybox(r,f,p,ink);
        vec3 base=body*(.911-.259*ss(.0,.013,hi))+.261*env;
        base+=.304*env*ss(.03,.94,dot(n,normalize(vec3(.18,-.935,.74))));
        float edgeInk=airy(d+.011,.0056);
        body=mix(body,base,edgeLight);
        body+=edgeInk*env*.093;
    }
    if(foil>.0){
        vec3 silver=vec3(.083,.138,.176);
        float sweep=dot(q,vec2(.746,.532))-.744+ss(2520.,2555.,f)*1.712;
        silver+=vec3(.321,.475,.462)*bell(sweep,.081)*(.412+.588*ss(.2,-.37,p.y));
        silver+=vec3(.124,.163,.185)*bell(sweep+.04,.073);
        silver+=.041*ice*airy(nearEdge+.013,.008);
        silver+=.319*skybox(reflect(normalize(vec3(film,-1913.)),n),f,q,vec3(.169,.171,.19))*edgeLight;
        body=mix(body,silver,foil);
    }
    body=mix(body,paper,inlay);
    body=mix(body,finalInk,soften0);
    return mix(col,body,mask);
}
float fullInk(vec2 q,float edge){
    float bounds=ss(80.,71.,abs(q.y))*ss(339.,317.,abs(q.x));
    float d=unpackD(textureLod(words,vec2(q.x+352.,q.y+88.)/vec2(704.,400.),0.).rg)*24.;
    return ss(edge,-edge,d)*bounds;
}
float brandFace(vec2 p,float width){
    vec2 q=p*.78125/width;
    vec2 k=clamp(q,vec2(-.497),vec2(.497));
    return (unpackD(textureLod(crest,k+.5,0.).rg)*.25+length(q-k))*width/.78125;
}
