// The same parametric paths drive a small web identity and the hero volume.
in vec2 grid;
out vec3 where;
out vec3 normal;
out vec3 across;
out vec4 coord;
out float tone;
out float open;
out float reach;
uniform int castOnly;
vec3 surface(float u,float v,float index,float a,float k,float inner,float spin,float stagger){
    float ca=cos(pi*u),sa=max(.0,sin(pi*u));
    float cheek=sqrt(max(.0,1.-v*v));
    float wide=pow(sa,.57);
    float curl=(.052+.147*k)*sin(u*pi);
    float tail=act.y;
    float layer=1.-inner*.32;
    float pinch=feel.x;
    float omega=act.w;
    float stretch=1.+k*(.073+.064*stagger)+.035*omega;
    float rim=.053*sa*sa;
    float base=.046+.082*act.z-.029*k;
    float blade=.91*u+base;
    float crossWind=.129+.081*k;
    float halfWidth=(.094+.225*u)*wide*(1.17-.09*inner);
    float z=(.174*sa-.123*u)*k+sin(pi*u+.05)*.034;
    vec2 p;
    // The film studies three silhouettes using the same optical system.
    if(model==0){
        p=vec2(blade,.18*u*u+.035*sa);
        p+=vec2(-.076,.12)*wide*v;
        p.y+=halfWidth*(.66+.083*k)*v;
        p.xy=rot(p,-.266*(1.-ca)*.5);
    }else if(model==1){
        float section=sqrt(wide);
        p=vec2(blade+.103*wide,.088*u+.194*sa);
        p+=vec2(-.058*u-.078*sa,.216*(.53+.47*u))*v*section;
        p.y+=.112*wide*v;
        p.x-=.106*v*sa*k;
    }else if(model==2){
        p=vec2(blade+.096*wide,-.128*sa+.316*u*u);
        p+=vec2(-.145*sa*sa,halfWidth*(.68+.21*sin(pi*u)))*v;
    }else if(model==7){
        float arc=.098*sa;
        float b=.199*(.39+.972*u)*pow(wide,.53);
        p=vec2(.072+.92*u,arc-.156*u*u);
        p+=vec2(.038*v*sa,.88*b*v);
        p+=k*vec2(.026*u-.132*v*sa,.084*sa+.069*v*wide);
        p.x+=.048*k;
    }else if(model==8){
        float b=.228*(.663+.624*u)*pow(wide,.961);
        p=vec2(.095+.888*u,-.09*sa-.181*u);
        p+=vec2(v*.061*wide,b*v);
        p+=k*vec2(.029*u-.084*v*sa,.036*sa+.051*v*sa);
        p.x+=.016*k;
    }else if(model==9){
        float b=(.174+.115*u)*pow(wide,.463);
        p=vec2(.059+.915*u,.133*sa-.131*u);
        p+=vec2(.05*sa,b*v);
        p+=k*vec2(.034*u+.013*wide-.158*v*sa,.021*u+.082*sa+.014*v*sa);
        p.x+=.038*k;
    }else if(model==4){
        // A rounded rectangular swatch flares to a six-point serifless asterisk.
        float b=.172*pow(wide,.64)*(.75+.25*u);
        p=vec2(.055+.94*u,v*b+.09*u*u);
        p.xy+=k*vec2(.133*sa*sa-.246*v*sa,.165*sa+v*.148*sa);
        p=rot(p,-.12*u);
    }else if(model==5){
        float section=pow(wide,.66);
        float b=.31*section*(.36+.84*u);
        p=vec2(blade,.066*sa+.226*u*u);
        p+=vec2(-(1.-u)*.06*v,b*v);
        p+=k*vec2(.092*u-.18*v*sa,.115*sa+.088*v*sa);
        p=rot(p,-.11*sa);
    }else if(model==6){
        float lobe=pow(wide,1.22);
        p=vec2(blade+.103*sa,-.098*sa+.064*ca*u);
        p+=vec2(-.158*v*sa,v*(.192+.097*u)*lobe);
        p+=k*vec2(.099*sin(pi*u)-v*u*.105,.256*u+.135*sa*v);
    }else{
        float rt=sqrt(wide);
        p=vec2(blade,-.06*sa+.154*u*u);
        p+=vec2(-.12*u*rt,halfWidth*.78)*v;
    }
    // Opening changes the local fold, tilt and reach. A dark inner fold remains visible.
    float fold=.36*sqrt(v*v+.018)+.64*(1.-cheek);
    float seam=.035*sa*sa;
    float flap=(.138+.078*u)*wide;
    z+=k*flap*(.75-fold);
    z+=k*wide*v*(.172*ca-.084);
    z+=k*.082*sa*sa*cheek;
    z+=.018*wide*cheek;
    z+=.069*k*sin(2.2*u+stagger)*sa;
    z+=inner*(-.128-.136*k);
    z+=.072*omega*wide*cos(3.55*u-.54);
    z+=.035*k*tail*wide*sin(6.7*u+v*.78+a+.2);
    float r=length(p);
    float flutter=k*(.095+tail*.045)*sin(a+tau*.088*time+v*.49);
    p=rot(p,stagger*.028*k + .214*k*u-.066*k*ca+flutter*sa);
    // Each major and minor lobe opens by a different amount on the same axis.
    float innerSize=mix(.56,.82,k);
    if(model==8)innerSize=mix(1.,.841,k);
    p*=mix(stretch,innerSize,inner)*mix(.89,1.,k);
    p+=vec2(1.,.04)*(pinch*.055)*mix(.34,1.,u);
    p=rot(p,a+spin);
    z-=.0;
    if(model>=4){
        // Keep the original drawn mark at z = 0 until the cursor enters.
        float pop=smoothstep(.04,.96,k);
        p*=mix(.79,1.01,pop)*mix(1.,model==8?1.+.118*pop:.51+.65*pop,inner);
        p=rot(p,(.074*inner+.114*stagger)*pop);
        z+=.231*(1.-inner)*pop*wide;
        z-=u*u*.14*pop;
        z+=pop*.061*wide*cos(8.*u+3.*v+stagger);
        z+=pop*.08*sa*(abs(v)*.48-v*v);
    }
    if(model>=7){
        p=rot(p,-.162*k*u-.055*k*stagger);
        p=rot(p,(model==8?-.067*k:-.042-.058*k)*inner);
        z-=inner*(.049+.04*k);
        z*=.836;
        if(model==8)z*=smoothstep(.0,.68,k);
    }
    // Aperture direction carries the actual silhouette away from the copy bounds.
    vec2 dir=rot(vec2(.653+.116*u,.0),a+spin+.14*act.y+.062*k);
    float gate=feel.y;
    p+=gate*dir*vec2(1.05,.704);
    z+=gate*(.196*u-.113+cos(3.*a-.14)*.146);
    vec3 q=vec3(p,z);
    float liftDistance=distance(q.xy,feel.zw);
    float lift=exp(-4.3*liftDistance*liftDistance)*pinch;
    q.xy=mix(q.xy,feel.zw,lift*.142);
    q.z+=lift*.181;
    if(model==8 && touchAt.w>.0 && abs(index-1.)<.1) {
        // Only the touched lobe takes load. The two optical plies move together.
        vec2 center=mix(vec2(.552,-.009),vec2(.336,-.181),act.x);
        float trough=bell((u-center.x)/.325)*bell((v-center.y)/1.21);
        float edge=bell((u-center.x)/.45)*smoothstep(.42,.95,abs(v));
        float pressure=touchAt.z;
        q.xy*=1.-pressure*(.137*wide+.054*trough);
        q.xy=rot(q.xy,pressure*(.064*u-.033)*sa);
        q.z+=pressure*(-.205*trough+.034*edge);
    }
    return q;
}
void main(){
    float n=pos.w;
    float j=float(gl_InstanceID);
    float inner=step(n-.5,j);
    j-=n*inner;
    float a=(j+(model==8?.115*act.x:(model>=7?.137:.5))*inner)*tau/n-.174;
    float stagger=cos(a-.86)*.79+sin(2.3*a+.94)*.21;
    float spin=inner*(.093-.089*act.x)+.032*act.y*sin(time*.95+a);
    if(model==8)spin=.019*inner*act.x+.017*act.y*sin(.876*time+a);
    float k=act.x;
    float center=1.-abs(2.*k-1.);
    k+=max(.0,center)*stagger*.332;
    float u=.5-.5*cos(grid.x*pi);
    float v=-cos(grid.y*pi);
    vec3 p=surface(u,v,j,a,k,inner,spin,stagger);
    where=turn*p;
    if(castOnly==1){
        gl_Position=vec4(ortho(where)*2.-1.,1.);
        return;
    }
    float e=.00071;
    float a1=clamp(u,e,1.-e),a2=clamp(v,-1.+e,1.-e);
    vec3 du=surface(a1+e,v,j,a,k,inner,spin,stagger)-surface(a1-e,v,j,a,k,inner,spin,stagger);
    vec3 dv=surface(u,a2+e,j,a,k,inner,spin,stagger)-surface(u,a2-e,j,a,k,inner,spin,stagger);
    across=turn*dv;
    vec3 n0=cross(du,dv);
    normal=turn*(n0*inversesqrt(max(1.e-18,dot(n0,n0))));
    coord=vec4(u,v,j,inner);tone=stagger;open=k;reach=length(p);
    float w=1.-where.z*opts.y;
    vec2 screen=pos.xy+jitter-vec2(960.,540.);
    gl_Position=vec4((screen*w+pos.z*where.xy)/vec2(960.,540.),-.324*where.z,w);
}
