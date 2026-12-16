// Match the point of the question to the bright outer star. The moon later
// admits a progressively wider, already running view of the desktop.
uniform sampler2D icon;
uniform sampler2D name;
uniform sampler2D source;
uniform sampler2D arrow;
uniform vec3 mount;
uniform vec3 rotation;
uniform vec3 pointer;
uniform float pressed;
const vec2 STAR=vec2(-202.,-150.);
const vec2 MOON=vec2(85.,-121.);
vec3 phosphor(vec3 c){
    vec3 y=pow(clamp(c*.968,vec3(0.),vec3(.992)),vec3(1./.48));
    vec3 a=2.32-2.08*y,b=.67*y-.118;
    return (b+sqrt(b*b+.708*a*y))/(2.*a);
}
vec3 glass(vec2 p,float width,vec3 scene){
    vec2 v=p/512.+.5;
    float zoom=mount.z;
    vec4 print=textureLod(icon,clamp(v,vec2(.0),vec2(1.)),max(0.,log2(width)-.18));
    float a=rectangle(p,vec2(157.))-98.5;
    float silhouette=ink(a,width*.67);
    float seam=gaussian((a+2.7)/(1.46+width*.47));
    float edge=gaussian((a+6.1)/(2.9+width*.55));
    float reflect=gaussian((p.x-.29*p.y-387.*(time-6.24))/91.);
    float glint=gaussian((p.x-.29*p.y-387.*(time-6.24))/29.);
    float outside=gaussian(max(0.,a)/42.);
    vec3 interior=phosphor(print.rgb);
    if(zoom>2.6){
        const vec3 stars[8]=vec3[8](
            vec3(108.67,61.60,6.48),vec3(148.38,90.91,8.29),
            vec3(150.82,169.1,5.11),vec3(136.6,185.09,6.28),vec3(176.5,186.,3.57),
            vec3(118.,199.07,6.23),vec3(225.43,243.12,7.23),vec3(129.96,285.96,6.21));
        for(int j=0;j<8;j++){
            vec2 v=p+vec2(256.)-stars[j].xy;
            float radius=stars[j].z;
            float r=length(v);
            float mask=ink(r-radius,.121+width*.62);
            vec3 flame=vec3(.039,.042,.17)+glassFlare(v,radius*1.52)*.039;
            flame=mix(flame,vec3(.91,.929,1.),mask);
            interior=mix(interior,flame,progress(radius+3.1,radius+1.2,r)*progress(2.6,5.3,zoom));
        }
    }
    vec3 cover=vec3(.54,.691,1.)*(.018*reflect+.004*glint);
    vec3 lip=vec3(.126,.172,.34)*(.71*seam+.103*edge);
    lip+=vec3(.976,.756,.541)*(.22*edge+.41*seam)*reflect;
    float height=progress(5.614,5.984,time);
    interior+=cover*height;
    interior+=lip;
    vec3 shadow=vec3(.002,.003,.008);
    scene=mix(scene,shadow,.57*outside);
    scene+=vec3(.017,.018,.036)*gaussian((a+.5)/8.);
    scene=mix(scene,interior,silhouette);
    vec2 star=p-STAR;
    float contract=1.-progress(5.53,5.881,time);
    float d=length(star)/11.86;
    float glow=gaussian(d/4.15);
    vec3 prism=vec3(.044,.045,.089);
    prism+=vec3(.165,.173,.305)*gaussian(d/3.82);
    prism+=vec3(1.,.592,.141)*gaussian(d/1.82);
    prism+=glassFlare(star,15.95);
    prism+=vec3(2.6,2.1,1.8)*ink(d-1.071,width/11.9);
    scene=mix(scene,prism,contract*progress(13.,6.,d));
    scene+=vec3(.013,.016,.028)*glow;
    float gleam=gaussian((time-6.813)/.12);
    scene+=vec3(.044,.067,.123)*gleam*outside*(.29+.79*edge);
    return scene;
}
vec3 branding(vec2 p,float px,vec3 scene){
    vec2 st=(p-vec2(321.,-166.))/vec2(1616.,328.68);
    if(min(st.x,st.y)<0.||max(st.x,st.y)>1.)return scene;
    vec2 uv0=st;
    float light=2.712*progress(5.672,6.212,time)-uv0.x-.63;
    float lifted=1.-progress(-.4,.15,light);
    uv0.y-=.162*lifted;
    float l=max(0.,log2(px*2124./1616.)-.3);
    float ink0=textureLod(name,uv0,l).r;
    float side=textureLod(name,uv0-vec2(.0026,.017),l).r;
    float visibility=progress(-.27,.13,light);
    float flash=gaussian((light-.089)/.169);
    float grain=gaussian((uv0.x+.19*uv0.y-1.59*(time-5.936))/.19);
    vec3 rim=vec3(.96,.54,.236);
    vec3 face=mix(vec3(.794,.795,.87),vec3(.616,.701,.815),st.y);
    face+=rim*(.643*flash+.21*grain);
    vec3 edge=vec3(.081,.098,.141)+rim*flash*.27;
    scene=mix(scene,edge,side*visibility);
    scene=mix(scene,face,ink0*visibility);
    return scene;
}
void main(){
    vec2 screen=(uv-.5)*gate;
    Eye cam=camera(screen,mount.xy,mount.z,rotation.x,rotation.y,rotation.z,1825.);
    vec2 p=hit(cam,0.).xy;
    float footprint=max(length(dFdx(p)),length(dFdy(p)));
    float intensity=progress(5.616,6.03,time);
    vec2 shadow=turn(uv-.5,-.32+rotation.z);
    float phase=fract(shadow.x*2.83-.233*time+.213);
    float shaft=.937-.796*progress(.0,.114,phase)*progress(.41,.289,phase);
    float depth=exp(-length((uv-vec2(.39,.267))*vec2(1.16,1.94)));
    vec3 blue=vec3(.041,.063,.132)*sq(depth)+vec3(.0019,.0038,.0086);
    vec3 dark=vec3(.0018,.0019,.0054);
    vec3 scene=mix(dark,blue,.58+.49*shaft);
    float angle=gaussian((shadow.x-.176*(time-5.614))/.228);
    scene+=vec3(.052,.031,.013)*angle*.25;
    scene+=vec3(.032,.039,.096)*gaussian(length(p-vec2(0.,-50.))/497.);
    float alpha=progress(5.529,5.905,time);
    vec3 label=branding(p,footprint,scene);
    scene=mix(scene,label,alpha);
    float edge=rectangle(p,vec2(157.))-98.5;
    if(edge<108.)scene=glass(p*(1.+pressed*.036),footprint,scene);
    if(time<5.74){
        float first=progress(5.411,5.663,time);
        float iris=progress(-.001,.32,first-.37*length(uv-.5));
        scene=mix(texture(source,uv).rgb,scene,iris);
    }
    if(time>=6.83){
        vec2 ym=p-MOON;
        float d=length(ym);
        float open=progress(6.886,7.213,time);
        float edge=gaussian((d-110.)/6.78);
        vec3 sun=vec3(1.36,1.18,.92)*ink(d-111.,footprint);
        scene=mix(scene,sun,open*ink(d-109.,footprint*1.64));
        scene+=vec3(.541,.452,.317)*open*(.41*edge+.29*gaussian(d/168.));
        float t=progress(7.044,7.436,time);
        float radius=111.+t*t*812.;
        float wipe=progress(-30.,24.,radius-d)*progress(7.032,7.174,time);
        scene=mix(scene,texture(source,uv).rgb,wipe);
    }
    vec2 at=(uv*gate-pointer.xy)/pointer.z+vec2(13.,10.);
    if(min(at.x,at.y)>.0&&at.x<72.&&at.y<88.){
        vec4 cursor=textureLod(arrow,at/vec2(72.,88.),max(0.,log2(4.*1920./size.x)-.27));
        float w=progress(6.197,6.414,time)*(1.-progress(7.278,7.421,time));
        scene=mix(scene,phosphor(cursor.rgb/max(.001,cursor.a)),cursor.a*w);
    }
    pixel=vec4(scene,1.);
}
