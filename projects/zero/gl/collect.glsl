// An editorial dissection. The order follows each semicircle at the
// held final orbit angle, so every petal gets its own clear layer.
// Within each bank live tissue lifts out, flattens by opening its arc,
// and then slides along its own midrib toward the near end of the line.
const int hierarchy[24]=int[24](10,1,4,6,9,0,3,6,8,11,2,5,8,11,2,5,7,10,1,4,7,9,0,3);
vec3 collectBlade(vec3 objectPoint,float rawId){
    vec3 p=lean(objectPoint);
    if(exhibit.x<2.5)return p;
    float progress=exhibit.y;
    float id=organ==5?4.+floor(h1(rawId+2.02)*20.):rawId;
    if((organ!=0&&organ!=5)||id<4.){
        // The underside should be inside the disk before the aperture
        // opens. Withdraw the sepals under the cap, followed by filaments.
        float pick=h1(id+13.41);
        bool underneath=organ==1||organ==0;
        float outset=underneath?.026+.014*pick:organ==3?.064+.037*pick:.091;
        float stop=underneath?.174+.024*pick:organ==3?.254+.023*pick:.281;
        float shrink=smoothstep(outset,stop,progress);
        return mix(p,vec3(0.,.19,0.),shrink*.9999);
    }
    float rank=sat((id-4.)/23.);
    float blade=h1(id+14.2),wave=h1(id+8.66);
    float phi=id*GOLD+.094*(blade-.5);
    float axis=exhibit.w;
    float heading=atan(-sin(pose.z)*sin(phi+pose.y),cos(phi+pose.y));
    float orbit=heading-axis;
    float side=sin(orbit)<0.?-1.:1.;
    float sweep=atan(sin(orbit)*side,cos(orbit)*side);
    float order=float(hierarchy[int(id)-4]);
    float ix=(order+.5)/12.;
    float enter=.006+.147*(1.-ix)+.046*rank;
    float finish=.786+.096*(1.-ix)+.054*rank;
    float s=smoothstep(enter,finish,progress);
    float transport=smoothstep(enter+.061,finish+.034,progress);
    float lift=sin(PI*s);
    vec3 r=rightVec(),v=towardEye(),u=cross(v,r);
    vec3 origin=vec3(0.,lens.y,0.);
    p-=origin;
    vec3 disk=vec3(dot(p,r),dot(p,u),dot(p,v));
    disk.xy=turn(-axis)*disk.xy;
    vec2 center=vec2(cos(orbit),sin(orbit))*mix(.56,.383,rank);
    vec2 local=disk.xy-center;
    float offset=.122*lift*(wave-.64);
    local=turn(-s*sweep-.076*lift+offset)*local;
    // Lay the unfurled tepal in its own local tangent plane. Its contour,
    // pigment, lengthwise curl and drops stay fixed to the tissue.
    vec3 longitudinal=radial(phi);
    vec3 across=radial(phi+PI*.5);
    vec2 flattened=side*vec2(dot(objectPoint,longitudinal)-mix(.609,.538,rank),-dot(objectPoint,across));
    local=mix(local,flattened,smoothstep(.259,.901,s));
    float slide=smoothstep(.528,1.227,progress);
    float run=(.5-ix)*2.87+.618*(slide-.537);
    float halfWidth=mix(.388,.217,rank)*(1.+.134*(wave-.5));
    float edge=halfWidth+.059-.044*slide+.015*(blade-.5)+exhibit.z;
    center=mix(center,side*vec2(run,edge),transport);
    center.y+=side*lift*(.126+.157*abs(.5-ix));
    disk.xy=local+center;
    float tissue=objectPoint.y-(-.102+.113*rank);
    float relief=1.692*(ix-.5)+.529*tissue+.008*side;
    disk.z=mix(disk.z,relief,smoothstep(.043,.643,progress));
    disk.xy=turn(axis)*disk.xy;
    return origin+r*disk.x+u*disk.y+v*disk.z;
}
