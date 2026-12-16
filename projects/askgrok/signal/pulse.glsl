// Exposure after Send. The action button lifts off the end of the field and the
// emitting pixels of the type close into a single signal.
uniform sampler2D form;
vec3 textAt(vec2 xy){return textureLod(form,.5+xy/vec2(1920.,1080.),0.).rgb;}
vec3 sparkle(vec2 p,float f){
    float size0=12.+7.*ss(438.,420.,f);
    vec3 shine=vec3(.0);
    for(int k=0;k<3;k++){
        float j=float(k);
        float pitch=size0*(.57+j*.387);
        vec2 uv=vec2(p.x/(pitch*1.35)-f*(.36+j*.33),p.y/pitch);
        vec2 cell=floor(uv);
        vec4 seeds=textureLod(salt,(cell+18.*j+.5)/256.,0.);
        float spark=ss(.74,.97,seeds.z);
        vec2 pos=fract(uv)-.5-.56*(seeds.xy-.5);
        vec2 scale=vec2(.123,.041)*(1.13-.33*j);
        float tail=gauss(pos/scale);
        shine+=mix(vec3(.18,.73,1.),vec3(.41,.99,.88),seeds.y)*spark*tail*(1.9-j*.42);
    }
    return shine;
}
vec3 nebula(vec2 p,float f){
    vec2 g=p/1080.;
    float phase=f*.076;
    vec2 u=rot(-.36)*g;
    vec3 col=vec3(.027,.031,.042);
    float fog=nv(u*vec2(2.,11.)+vec2(.031,.017)*f);
    fog+=.41*nv(u*vec2(4.,24.)+1.6+f*.023);
    col+=mix(vec3(.045,.16,.29),vec3(.059,.51,.459),.5+.47*sin(g.x+phase))*
        gauss(vec2(u.x*1.23,u.y*4.3))*(.089+.378*fog*fog)*win(415.,445.,446.,468.,f);
    return col;
}
vec3 coreFlare(vec2 q,float f){
    float d=length(q);
    vec3 color=mix(vec3(.26,.64,1.),vec3(.22,.936,.826),.5+.45*cos(q.x*.005+.4));
    float tick=bell(f-449.,3.7);
    vec3 flare=color*(.74*airy(d,62.)+.28*airy(d,235.));
    float y=q.y;
    float x=q.x;
    float ring=ss(419.,432.,f);
    float edge=bell(y,1.02+.26*tick);
    flare+=color*airy(y,3.8)*.081*bell(x,290.);
    flare+=vec3(.75,.99,.96)*edge*airy(x,164.+610.*tick)*(.48+.58*tick);
    flare+=color*bell(x,267.+270.*tick)*(.13+.3*tick)*airy(y,16.);
    flare+=vec3(.29,.85,1.)*airy(y,6.1)*gauss(vec2(x/235.,y/150.))*.28;
    float polar=atan(q.y,q.x);
    float light=nv(vec2(cos(polar)*31.+f*.023,sin(polar)*31.));
    float rx=length(q-vec2(.0,7.));
    flare+=color*(.074+.392*light)*airy(rx-(61.+10.*(f-421.)),12.)*ring*ss(436.,423.,f);
    flare+=.46*ice*bell(d,182.)*tick;
    return flare;
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    float k=curve(427.,454.,f,2.38);
    float mix0=ss(417.,426.,f);
    float center=mix(150.*(4.68+.132*ss(427.,403.,f)),.0,k);
    float head=ss(423.,440.,f);
    vec2 q=p-vec2(center,.0);
    vec2 point=q+vec2(703.,.0);
    float departure=ss(420.,426.,f);
    float light=bell(f-449.,2.85);
    float opacity=ss(422.,432.,f);
    vec3 back=nebula(p,f);
    vec3 col=back;
    if(f<442.){
        float rise=sq(ss(421.,440.,f));
        vec2 coord=point;
        float direction=mix(-1062.,934.,curve(417.,445.,f,1.63));
        float activity=ss(417.,424.,f)*ss(441.,433.,f);
        float aa=1.07*1080./size.y;
        float phase=ss(-122.,83.,direction-coord.x);
        float spread=1.+1.72*bell(f-433.,4.7);
        float before=ss(-946.,-750.,coord.x)*ss(801.,713.,coord.x);
        float waist=bell(direction-coord.x,87.);
        float pull=bell(direction-coord.x,237.);
        vec2 uv=coord;
        uv.x-=114.*phase;
        uv.y*=1.+phase*phase*2.;
        vec3 base=textAt(mix(p,uv,departure));
        col=mix(base,back,phase);
        col=mix(col,back,ss(433.,442.,f));
        vec3 arrow=vec3(.21,.89,.75);
        vec3 peak=ice*.8+.1;
        float u=direction-coord.x;
        vec2 units=vec2(16.0,12.);
        // Only the moving front splinters. Keep all incoming letterforms intact.
        for(int i=0;i<2;i++){
            float layer=float(i);
            vec2 grid=units*(1.-layer*.53);
            vec2 op=coord;
            op.x-=1.4*pow(max(f-417.,.0),1.85)*(.33+.081*layer);
            op.y*=1.-.514*pull*ss(.0,296.,u+251.);
            vec2 cell=floor(op/grid);
            vec4 r=textureLod(salt,(cell+94.*layer+.5)/256.,0.);
            float v=ss(.35,.91,r.x);
            float shard=airy(u-104.*r.z+27.,83.+103.*r.w)*gauss(vec2(.0,op.y/(77.+21.*r.z)));
            float streak=ss(-124.,112.,u);
            vec2 inner=(fract(op/grid)-.5)*grid;
            vec2 dimension=mix(vec2(.48,.46),vec2(.43,.076),streak);
            float mask=cover(sdBox(inner,grid*dimension*v),aa*.71);
            vec3 tint=mix(vec3(.016,.44,1.),vec3(.58,1.,.876),r.w+.08);
            col+=tint*mask*shard*v*(.995-.53*layer)*activity*before*ss(-115.,136.,u+174.);
        }
        col+=arrow*waist*bell(coord.y,111.)*activity*.17*before;
        col+=peak*pull*airy(coord.y,53.)*activity*.091*before;
        col+=vec3(.47,.91,1.)*pull*airy(coord.y,4.)*activity*.47*before;
    }
    float d=length(q);
    float r=65.5-54.*ss(423.,445.,f);
    float coast=bell(f-437.,5.);
    float reach=94.+154.*coast;
    float plume=ss(-61.,132.,q.x)*bell(q.x-169.,274.);
    vec3 tint=mix(vec3(.16,.68,1.),vec3(.32,.89,.73),ss(168.,638.,q.x));
    float tap=bell(q.y,14.+29.*coast)*plume*ss(425.,438.,f);
    float surge=win(427.,438.,443.,451.,f);
    col+=tint*tap*surge*.28;
    col+=sparkle(q,f)*plume*bell(q.y,64.)*surge;
    vec2 ray=rot(.028*cos(f*.17))*q;
    col+=vec3(.34,.95,.97)*plume*airy(ray.y,6.)*surge;
    col+=coreFlare(q,f)*(.433+.226*head)*mix0;
    float edge=cover(d-r,2.8);
    vec3 seal=vec3(.961,.985,.99)-(.092+.075*cos(atan(q.y,q.x)+f*.27))*bell(d-r,.094*r)*opal;
    col=mix(col,seal,edge*ss(420.,428.,f));
    col+=vec3(.315,.82,.94)*airy(d-r,5.+12.*coast)*mix0*.235;
    col+=vec3(.47,.88,.95)*bell(d,109.)*(.41*coast+.48*light);
    col+=vec3(1.)*gauss(q/vec2(44.+52.*light,14.+29.*light))*head;
    col+=.009*(grain(gl_FragCoord.xy+.078*f)-.5);
    fragColor=vec4(col,1.);
}
