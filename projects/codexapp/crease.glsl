// A continuous section through the exact twelve source rows and the six visible lobes.
// Both long sides taper to the same derivative and true contact as the regular surface.
uniform vec4 drawIn;
uniform vec4 printView;
out vec4 foldData;
out vec3 localN;
vec2 flatUV(float u,float v,float j){
    float row=j<.5?2.:(j<1.5?4.:(j<2.5?5.:(j<3.5?3.:(j<4.5?1.:0.))));
    bool left=j>1.5&&j<4.5;
    return vec2(left?1.-u:u,(row+.5+.5*(left?-v:v))/6.);
}
float phase(vec2 uv,float u,float j,float a){
    float dist=length((uv-drawIn.yz)*vec2(.82,1.));
    float sweep=.024+.061*(1.-uv.x)+.183*dist+.112*u;
    float offset=mix(.021,sweep,drawIn.w)+.031*(.5+.5*sin(a+.487));
    return smoothstep(offset,.65+offset,drawIn.x);
}
vec3 path(float u,float v,float index,float a,float k,float inner,float spin,float stagger){
    vec3 surfacep=turn*surface(u,v,index,a,k,inner,spin,stagger);
    vec2 print=flatUV(u,v,index);
    float s=phase(print,u,index,a);
    float wave=4.*s*(1.-s);
    float r=2.*(print.y-.5);
    float bareZ=-inner*.048;
    float puff=smoothstep(.04,.31,s);
    float arc=pow(max(.0,sin(u*pi)),.482);
    float turnSide=index<1.5||index>4.5?1.:-1.;
    vec2 letter=print;
    letter.x-=(print.x-.5)*.167*pow(abs(v),4.)*puff;
    letter.y+=turnSide*(v/12.)*(arc-1.)*puff;
    vec2 xy=(letter*printView.zw+printView.xy-pos.xy)/pos.z;
    vec3 flatPaper=vec3(xy*(1.-bareZ*opts.y),bareZ);
    vec3 q=mix(flatPaper,surfacep,s);
    float tint=cos(1.43*a-.64);
    float wing=sin(u*pi);
    float twist=sin(2.6*u-.62-r*.73);
    vec3 dart=vec3(-.103*r,.093*cos(a-1.6),.084*stagger);
    q+=wave*dart;
    q.x+=wave*(.091*stagger+.119*twist*r)*wing;
    q.y+=wave*(.092*twist+.043*v*tint+.117*r*wing);
    q.z+=wave*(.038+.314*wing+.144*twist-.148*tint-.23*inner+.136*cos(a-.3));
    q.z+=wave*.18*v*(.75-u+sin(2.2*a))*(.16+.84*wing);
    return q;
}
