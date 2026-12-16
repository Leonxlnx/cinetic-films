out vec2 st;
out vec4 axes;
flat out vec4 paintCell;
flat out vec4 layers0;
flat out vec4 optics;
flat out vec4 charge;
vec3 around(vec3 q,float roll,float pitch,float yaw){
    q.xy=rot(roll)*q.xy;
    q.xz=rot(-yaw)*q.xz;
    q.yz=rot(-pitch)*q.yz;
    return q;
}
vec3 world(vec3 q,float yaw,float pitch,float bank){
    vec3 n=vec3(sin(yaw)*cos(pitch),sin(pitch),cos(yaw)*cos(pitch));
    vec3 right=vec3(cos(yaw),0.,-sin(yaw));
    vec3 down=cross(n,right);
    return vec3(rot(-bank)*vec2(dot(q,right),dot(q,down)),dot(q,n));
}
void main(){
    // 40 columns and 30 rows, continuously projected from the privileged seat to the full batch.
    int id=gl_InstanceID;
    int xx=id%40-20;
    int yy=id/40-15;
    vec2 grid=vec2(float(xx),float(yy));
    float zIndex=float(xx)+.37*float(yy);
    bool focus=id==620;
    bool first=id==861;
    float f=frame;
    float t=ss(1339.,1386.,f);
    float a=curve(1340.,1398.,f,1.763);
    float b=curve(1382.,1421.,f,1.716);
    float c=curve(1414.,1483.,f,1.875);
    float departure=curve(1481.,1544.,f,1.913);
    float plane=win(1342.,1379.,1385.,1420.,f);
    float right1=ss(1337.,1388.,f);
    float feed=curve(1352.,1428.,f,1.47);
    float broad=ss(1413.,1478.,f);
    float lane0=win(1362.,1418.,1474.,1532.,f);
    float lane1=curve(1357.,1420.,f,1.734);
    float mt=ss(1354.,1399.,f);
    float l=ss(1374.,1418.,f);
    float timing=(f-1395.)*.062;
    float dist=sin(PI*a);
    float mag=mix(2.134,.236,1.-pow(max(0.,1.-a),2.71));
    mag=mix(mag,.282,l);
    float tilt=win(1342.,1374.,1378.,1418.,f);
    float yaw=.037*(1.-t)+.366*tilt;
    float pitch=-.008*(1.-t)+.541*tilt+1.319*lane1;
    float roll=-.153*plane-.087*sin(PI*b)+.018*c;
    vec2 travel=vec2(1.34*feed-1.11*plane,1.2*feed+3.26*c);
    vec2 index=grid-travel;
    vec2 corner=vec2(gl_VertexID%2,gl_VertexID/2)*2.-1.;
    vec2 u=corner*vec2(514.,494.);
    vec3 origin=vec3(index*vec2(1084.,1153.),.0);
    origin.y-=180.*(1.-t);
    float wave=sin(index.x*.521+index.y*.24-1.91*feed);
    float drift=t*(1.-b);
    float seed=hash21(grid);
    float lateral=win(1342.,1373.,1382.,1412.,f-.76*index.x);
    float outer=win(1387.,1421.,1469.,1514.,f);
    float rim=lane1;
    float rate=(f-1377.)*.064;
    float delta=sin(.37*index.y+.482*index.x-rate);
    origin.x+=130.*drift*sin(index.y*.71+.02*f);
    origin.z+=(-271.+287.*wave)*drift;
    origin.z-=.026*index.x*index.x*142.*l;
    float fold=win(1371.,1391.,1399.,1419.,f-2.2*grid.x-.94*grid.y);
    float show=ss(1369.,1421.,f-.71*grid.x);
    float snap=bell(f-1421.-index.x*2.1+index.y*2.,8.91);
    float x0=-.421*lateral-.235*fold-.13*snap;
    float y0=.331*plane+.279*show+.312*fold+.171*snap;
    float angle=wave*.044*drift;
    float surf=win(1399.,1429.,1478.,1496.,f);
    float hour=f-1478.;
    float wavelet=ss(1380.,1404.,f)*bell(f-1444.-grid.y*1.831-.488*grid.x,3.98);
    float page=curve(1481.,1522.,f,1.86);
    float clear=curve(1470.,1527.,f-index.y*1.08+abs(index.x)*.323,2.4);
    float sky=ss(1484.,1518.,f);
    if(!first){
       origin.z-=4210.*clear-156.*wavelet;
       origin.y+=477.*clear;
       y0-=.442*clear-.182*wavelet;
    }
    else{
       float power=win(1470.,1483.,1493.,1516.,f);
       origin.z+=power*66.+156.*wavelet;
       y0=y0+.182*wavelet;
       x0=x0+.141*power;
    }
    vec3 v=around(vec3(u,.0),angle,y0,x0);
    vec3 coeff=world(around(vec3(.0,.0,1.),angle,y0,x0),yaw,pitch,roll);
    vec3 center=world(origin,yaw,pitch,roll)*mag;
    vec3 actual=world(v,yaw,pitch,roll)*mag+center;
    float lens=mix(2440.,1583.,l);
    float depth=1.-actual.z/lens;
    float baseDepth=1.-center.z/lens;
    float shift=lane1*456.;
    center.y+=shift*baseDepth;
    actual.y+=shift*depth;
    float progress=.0;
    if(first){
        float g=sin(PI*page);
        vec2 end=vec2(-164.08,-126.576);
        float zoom0=.36136667;
        vec2 startPos=vec2(-161.,530.);
        float nMag=mix(mag,zoom0,page);
        vec3 face=around(vec3(u,.0),.049*g,.0,-.17*g);
        float z=1.-face.z*zoom0/lens;
        vec2 steady=(end+vec2(-29.,-82.)*g)*z+face.xy*zoom0*(1.+.204*g);
        actual.xy=mix(actual.xy,steady,page);
        depth=mix(depth,z,page);
        center.xy=mix(center.xy,end,page);
        baseDepth=mix(baseDepth,1.,page);
        coeff.z=mix(coeff.z,1.,page);
        mag=nMag;
        progress=page;
    }
    float fade=smoothstep(.15,.43,baseDepth);
    float night=ss(1351.,1387.,f);
    float spec=sin(.67*grid.x-.249*grid.y+rate);
    vec2 aperture=vec2(960.,540.);
    float near=ss(1341.,1356.,f);
    int person=(id*17+2*yy+6+80*60-620*17%60)%60;
    if(focus)person=6;
    if(first)person=0;
    float fog=ss(1.29,3.719,baseDepth)*night;
    float blur=clamp(.0157*max(.0,abs(center.z-416.*plane)-99.)*tilt,.0,14.);
    blur+=.016*max(.0,abs(actual.z+232.)-186.)*outer;
    if(!first)fade*=(1.-sm(1479.,1497.,f-grid.y*.13));
    if(first)blur*=1.-page;
    charge=vec4(wavelet,sky,surf,progress);
    axes=vec4(u,depth,mag);
    paintCell=vec4(fade,float(person),focus?.0:1.,fog);
    layers0=vec4(seed,tilt,outer,near);
    optics=vec4(abs(coeff.z),spec,blur,delta);
    st=.5+u/vec2(960.,920.);
    gl_Position=vec4(actual.xy/aperture,depth-.18,depth);
    if(fade<.001||abs(center.x)>baseDepth*960.+mag*1081.||abs(center.y)>baseDepth*540.+mag*1165.)gl_Position=vec4(3.,3.,1.,1.);
}
