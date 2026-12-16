in vec2 grid;
uniform vec4 printView;
uniform vec4 tension;
uniform vec4 treatment;
out vec3 place;
out vec2 uv0;
out vec4 state;
out vec3 localN;
vec3 bend(vec2 point,out vec4 record){
    float i=mod(float(gl_InstanceID),2.);
    float signum=2.*i-1.;
    float top=tension.x, twist=tension.y, going=tension.z, extra=tension.w;
    float first=mix(450.*point.y,450.+630.*point.y,i);
    vec2 uv=vec2(point.x,first/1080.);
    vec2 flatPoint=printView.xy+uv*printView.zw;
    vec2 p=flatPoint-vec2(960.,540.);
    float d=abs(first-450.);
    float up=d/540.;
    float lane=top*(1.-.025*up);
    float phase=twist*.5+.5;
    float travel=twist*204.*treatment.x;
    float x0=p.x/960.;
    p.x+=lane*signum*travel;
    float x=(p.x+50.)/960.;
    float seat=sin(1.54*x+.14+twist*.84);
    float angle=sin(2.46*x-.84*twist-signum*.62);
    float ridge=cos(1.83*x+1.+twist*.29);
    float neck=bell((d-34.)/123.);
    float rail=bell((x-.27*signum+twist*.44)/.41);
    float depth=bell((x*.7-.25-.49*twist)/.246);
    float sway=treatment.y;
    float motion=sin(twist*2.15);
    p.x+=lane*(signum*(-27.-29.*ridge)+d*.091*angle);
    p.y+=lane*signum*(218.+31.*angle+.08*d*seat);
    p.y+=lane*(24.*(seat-.53)+sway*(45.*motion*x-31.*depth));
    p.y+=lane*signum*(36.*up*angle+12.*motion);
    float z=lane*(-33.+132.*seat-122.*up+74.*rail*signum);
    z+=lane*neck*(113.+24.*ridge);
    z-=lane*exp(-d/28.)*76.;
    z+=sway*lane*neck*(109.*depth+51.*angle+67.*twist*x);
    float stripe=bell((first-495.)/53.);
    float thrust=bell((x-extra)/.39);
    float pulse=.35+.65*thrust;
    z+=going*stripe*pulse*58.;
    z-=going*(1.-stripe)*37.;
    p.y+=going*stripe*pulse*7.;
    record=vec4(signum,d,x,depth);
    return vec3(p,z);
}
// Pair 0 is the two files, pair 1 the two curved cut faces
// and pair 2 their soft projected band, all in page coordinates.
out vec2 fiber;
vec3 warp(vec2 point,out vec4 record){
    float i=mod(float(gl_InstanceID),2.);
    if(gl_InstanceID<2) return bend(point,record);
    vec3 lip=bend(vec2(point.x,1.-i),record);
    float t=point.y;
    float j=record.x;
    float x=record.z;
    float swing=.5+.5*sign(j)*sin(2.4*x+1.3*tension.y);
    float pressure=tension.x*(.72+.62*swing);
    float radius=38.0*pressure;
    float a=1.41*t;
    float roll=1.-cos(a);
    if(gl_InstanceID>3) {
        float inv=1./(1.-lip.z*.00051);
        vec2 screen=lip.xy*inv;
        float reach=253.*smoothstep(.41,.89,tension.x);
        screen.y+=j*43.-j*reach*t;
        float zdepth=-513.;
        return vec3(screen*(1.-zdepth*.00051),zdepth);
    }

    lip.y-=j*radius*(.21*t+.79*sin(a));
    lip.z-=2.2*radius*roll;
    lip.x+=radius*(.12*cos(x+1.6*tension.y)+.11*sin(tension.y-3.*x))*roll;
    return lip;
}

void main(){
    fiber=vec2(floor(float(gl_InstanceID)/2.),grid.y);
    float i=mod(float(gl_InstanceID),2.);
    vec4 unused;
    vec2 h=vec2(.0006,.0);
    vec3 du=warp(grid+h,unused)-warp(grid-h,unused);
    vec3 dv=warp(grid+h.yx,unused)-warp(grid-h.yx,unused);
    localN=normalize(cross(du,dv));
    place=warp(grid,state);
    float w=1.-place.z*.00051;
    uv0=vec2(grid.x,mix(450.*grid.y,450.+630.*grid.y,i)/1080.);
    gl_Position=vec4((place.xy+w*jitter)/vec2(960.,540.),-.00073*place.z,w);
}
