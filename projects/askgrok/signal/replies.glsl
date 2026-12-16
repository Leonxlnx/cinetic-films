// A curved Slack conversation. Color in this pass is premultiplied display space.
uniform sampler2D last;
uniform sampler2D dialogue;
uniform sampler2D bits;
uniform sampler2D ticker;
const vec3 coal=vec3(7.,9.,12.)/255.;
const vec3 teal=vec3(.32,.954,.817);
const vec3 lightBlue=vec3(.34,.693,1.);

vec4 onPage(vec2 p,float f,float screenFocus,out vec2 uv,out float alt){
    // Solve the optical path to the continuous, curved reading surface.
    float lit=sm(214.,245.,f);
    float toEli=curve(237.,262.,f,1.85);
    float toMaya=curve(278.,303.,f,2.1);
    float yes=curve(308.,333.,f,1.93);
    float bend=curve(314.,355.,f,2.);
    float dive=go(323.,359.,f,2.88);
    float sh=win(229.,252.,270.,314.,f);
    float mag=1.3235294+lit*.207-.142*sh+.23*toMaya-.79*yes-.33*bend;
    float x0=451.82353-147.*lit+154.*toEli-104.*toMaya+44.*yes;
    float y0=68.+19.*lit+252.*toEli+306.*toMaya+286.*yes+1702.*dive;
    float ang=lit*(.235-.45*toMaya+.17*yes);
    float tilt=lit*(-.16+.33*toEli-.21*toMaya+.43*bend);
    float bank=lit*(-.083+.132*toEli-.075*toMaya-.222*bend);
    float rad=mix(7800.,967.,lit)+413.*ss(275.,337.,f);
    float lens=1350.;
    vec3 cam=vec3(0.,0.,lens/mag);
    vec3 v=vec3(rot(-bank)*p,-lens);
    cam.xz=rot(ang)*cam.xz;
    cam.yz=rot(tilt)*cam.yz;
    v.xz=rot(ang)*v.xz;
    v.yz=rot(tilt)*v.yz;
    v=normalize(v);
    cam.z+=rad;
    float b=dot(cam.yz,v.yz);
    float a=dot(v.yz,v.yz);
    float c=dot(cam.yz,cam.yz)-rad*rad;
    float h=b*b-a*c;
    float t=(-b-sqrt(max(.0,h)))/a;
    vec3 hit=cam+v*t;
    vec2 l=vec2(hit.x,rad*atan(hit.y,hit.z));
    uv=l+vec2(x0,y0);
    alt=0.;
    if(h<=.0||abs(l.y)>1130.||uv.y< -270.||uv.y>=1112.||uv.x< -16.||uv.x>=837.)return vec4(.0);
    float row=uv.y< -23.?4.:uv.y<208.?0.:uv.y<515.?1.:uv.y<819.?2.:3.;
    float top=row<.5?0.:row<1.5?222.:row<2.5?526.:row<3.5?830.:-231.;
    vec2 item=uv-vec2(0.,top);
    if(item.y< -6.||item.y>=261.)return vec4(.0);
    float start=row<.5?214.:row<1.5?236.:row<2.5?272.:row<3.5?307.:219.;
    float appear=ss(start,start+13.,f);
    float illum=ss(623.,108.,abs(l.y));
    float plane=dot(hit-vec3(.0,.0,rad),v);
    float soft=sat(abs(l.y)*.0019);
    float depth=abs(plane)*.013+abs(l.y)*.0071;
    float stride=2.*(screenFocus+depth*soft)/(mag*ss(.0,.8,sqrt(h)/rad)+.0001);
    float blur=clamp(log2(max(1.,stride)),.0,5.4);
    float g=ss(729.,125.,abs(l.y));
    if(item.x>150.){
        float m=1.-ss(start+1.,start+15.,f-item.x*.006);
        item.x-=70.*m*m;
        appear*=1.-m;
        blur+=m*1.6;
    }
    vec2 tex=(vec2(28.,24.+row*304.)+item)/vec2(880.,1520.);
    vec4 post=textureLod(dialogue,tex,blur);
    if((row==1.||row==2.)&&item.y>=161.){
        float trigger=row<1.5?258.:296.;
        float n=f-trigger;
        float pop=land(-1.,8.,n,2.)+.166*bell(n-5.,1.7);
        float qty=row<1.5?min(3.,floor(max(.0,n*.278))):min(2.,floor(max(.0,n*.276)));
        float delta=fract(max(.0,n*.278));
        float pressure=1.+.054*bell(delta-.12,.105)*win(.0,4.,8.,13.,n);
        vec2 point=(item-vec2(240.,209.))/max(.008,pop*pressure);
        vec2 tile=vec2(48.+qty*205.+(row-1.)*12.,322.4+(row-1.)*66.);
        vec4 emoji=textureLod(ticker,(tile+point*.60)/vec2(960.,444.),max(.0,blur-.73));
        emoji*=ss(.0,3.,n)*ss(87.,77.,abs(point.x))*ss(50.,42.,abs(point.y));
        post=emoji;
        alt=.43*bell(n-5.,3.)*gauss((item-vec2(219.,212.))/vec2(101.,49.));
    }
    vec3 tint=mix(vec3(.995,1.,1.),vec3(.48,.67,.84),.55*soft);
    post.rgb*=tint;
    post*=appear*(.149+.851*illum);
    return post;
}

vec3 messagePlane(vec2 p,float f){
    float cameo=win(219.,245.,319.,355.,f);
    vec2 uv;float hit;
    vec4 type=onPage(p,f,.94*1080./size.y,uv,hit);
    vec3 bg=coal;
    float v=.21*gauss((p-vec2(1100.,-556.))/vec2(896.,343.));
    v+=.29*gauss((p-vec2(-860.,545.))/vec2(367.,516.));
    float spark=ss(233.,269.,f);
    vec3 fog=vec3(.145,.65,.92)*v*sq(cameo);
    fog+=vec3(.025,.271,.196)*gauss((p-vec2(735.,463.))/vec2(601.,465.))*cameo*.48;
    float tilt=.44-.69*ss(259.,294.,f);
    vec2 b=rot(tilt)*p;
    float reflect=bell(b.x-mix(-1132.,1482.,ss(235.,316.,f)),117.);
    bg+=fog;
    bg+=hit*vec3(.16,.42,.49);
    vec3 col=bg*(1.-type.a)+type.rgb;
    col+=.048*vec3(.52,.96,1.)*reflect*gauss(p/vec2(731.,431.))*cameo;
    return col;
}
vec4 swarm(vec2 p,float f,float softness){
    float t=ss(310.,366.,f);
    float w=ss(387.,426.,f);
    float pitch=mix(.53,.20,t);
    float bank=-.11-.12*sin(f*.057)+w*.67;
    vec2 s=rot(bank)*p;
    // The notes split and pass over and under the reply count.
    float separation=sm(332.,372.,f);
    float hole=(.58+.42*sq(cos(s.x*.0012)))*143.*separation;
    float dz=1.+s.y*.00019*smoothstep(.0,1.,t);
    vec2 u=(s*vec2(1.,1.+.061*t))/max(.16,dz);
    u.y+=-.000194*u.x*u.x+.074*u.x*sin(f*.061);
    u.y-=hole*tanh(u.y/184.);
    float k=1.73-.78*t+.39*w;
    vec2 t0=u/vec2(412.,109.)/k;
    float row=4.5;
    float roll=2.59*ss(313.,360.,f)+7.31*curve(326.,385.,f,1.57)+1.62*ss(347.,416.,f);
    vec2 q=t0;
    q.x+=row+.37*cos(f*.039);
    float lane=floor(q.x);
    q.y+=roll-5.03+.266*(lane-4.)+.34*sin(4.44*lane);
    q.y+=2.1*w;
    float ii=floor(q.y)*9.+lane;
    if(ii<0.||ii>80.||lane<0.||lane>8.)return vec4(.0);
    vec2 at=(vec2(mod(ii,8.),floor(ii/8.))+fract(q))/vec2(8.,11.);
    float defocus=2.35*sat(abs(p.y)/565.)+.93*ss(347.,379.,f);
    float lod=clamp(log2(1.35*softness/k)+defocus,.0,4.);
    vec4 a=textureLod(bits,at,lod);
    a*=ss(.0,.07,fract(q.x))*ss(1.,.959,fract(q.x))*ss(.0,.127,fract(q.y))*ss(1.,.877,fract(q.y));
    float h=gauss((p+vec2(.0,24.))/vec2(482.,157.));
    float b0=1.-.997*ss(.18,.67,h)*ss(325.,352.,f);
    float b1=(.40+.44*sq(cos(.77*lane-.039*f)))*b0;
    return a*b1;
}
float name(vec2 p,vec2 origin,float w,float h,float sm){
    vec2 u=p+origin;
    return textureLod(ticker,u/vec2(960.,444.),sm).a*ss(w,w-7.,abs(p.x))*ss(h,h-6.,abs(p.y));
}
float reel(vec2 q,float digit,float blur){
    float dy=97.;
    float i=floor(digit);
    float t=fract(digit);
    float y=q.y+t*dy;
    if(y>dy*.5){i++;y-=dy;}
    if(y<-.5*dy){i--;y+=dy;}
    vec2 p=vec2(q.x,y);
    vec2 uv=vec2(48.+mod(i,10.)*96.,220.);
    float v=name(p,uv,41.,46.,blur);
    return v*ss(51.,38.,abs(q.y))*ss(47.,35.,abs(y));
}
vec3 tally(vec2 p,float f,vec3 bg){
    float in0=ss(332.,354.,f);
    float land3=curve(358.,380.,f,2.);
    float kick=bell(f-376.,3.2);
    float out0=ss(406.,431.,f);
    float scale=.93+.127*in0+.036*kick+.7*out0;
    p/=scale;
    p.y-=22.*sq(1.-in0);
    p.x+=107.*land3;
    float row=81.*curve(331.,380.,f,1.75);
    float slide=ss(.61,1.,fract(row*.1));
    float rpm=1.-ss(360.,380.,f);
    float soft=clamp(log2(1.95*1080./(size.y*scale)),0.,2.);
    float balance=ss(321.,349.,f-p.x*.036);
    float high=floor(row*.1)+slide;
    float ten=reel(p-vec2(-183.,.0),high,soft+.68*rpm);
    float oneN=reel(p-vec2(-133.+10.*ss(366.,380.,f),.0),row,soft+1.6*rpm);
    float number=max(ten,oneN)*in0;
    float noun=name(p-vec2(56.,.0),vec2(249.,75.),147.,62.,soft+2.42*(1.-balance))*balance;
    float suffix=ss(363.,383.,f-p.x*.003);
    vec2 q=p-vec2(296.+46.*sq(1.-suffix),17.*(1.-suffix));
    float after=name(q,vec2(668.,75.),118.,62.,soft+2.88*(1.-suffix))*suffix;
    vec3 col=mix(bg,mix(lightBlue,vec3(.48,1.,.89),ss(332.,380.,f)),number);
    col=mix(col,vec3(.95,.972,.994),max(noun,after));
    return mix(col,bg,out0);
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920,1080);
    float sweep=ss(317.,348.,f);
    vec3 col=coal;
    if(f<353.){
        col=messagePlane(p,f);
        if(f<231.){
            vec3 team=texture(last,st).rgb;
            float a=ss(210.,231.,f);
            col=mix(team,col,a);
        }
    }
    if(f>317.){
        vec3 atmosphere=coal+vec3(.027,.167,.23)*gauss((p-vec2(-770.,-598.))/vec2(590.,590.));
        atmosphere+=vec3(.01,.21,.23)*gauss((p-vec2(690.,476.))/vec2(575.,311.));
        int samples=quick==1.?2:4;
        vec4 t=vec4(0.);
        for(int i=0;i<4;i++){
            if(i>=samples)break;
            float shutter=((float(i)+.5)/float(samples)-.5)*.64;
            t+=swarm(p,f+shutter,1080./size.y);
        }
        t/=float(samples);
        float shadow=ss(395.,427.,f);
        vec3 veil=t.rgb+atmosphere*(1.-t.a);
        veil=mix(veil,coal,.75*shadow);
        col=mix(col,veil,sweep);
        if(f>330.)col=tally(p,f,col);
    }
    col+=(grain(gl_FragCoord.xy+f*.23)-.5)*.008;
    fragColor=vec4(col,1.);
}
