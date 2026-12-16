#include "hardware.glsl"
void main(){
    const vec2 mm=vec2(32.,18.);
    float j=abs(blade)-1.;
    float s=sign(blade);
    float localY=s*(slot.y-divider)-j*H;
    float l=localY;
    float x=slot.x;
    float g=clamp(s*(localPos.y-divider),0.,30.);
    float z=localPos.z;
    vec2 tex=slot/mm+.5;
    float px=length(vec2(dFdx(slot.x),dFdy(slot.x)));
    float py=length(vec2(dFdx(slot.y),dFdy(slot.y)));
    float pitch=max(.0022,.74*max(px,py));
    float defocus=abs(viewZ-camLens.x)*.051*plane;
    float footprint=max(pitch,defocus);
    float halfWidth=footprint*.652+.001;
    // The mask is cut in rest coordinates. As the leaves shear the
    // counters depart with their own physical piece of the shutter.
    float glyph=texture(title,tex).r/88.;
    float d=-glyph;
    float halfRule=10.05+.06*cos(time*.88);
    float edgeRuler=min(halfRule-abs(x),.086-s*(slot.y-divider));
    d=min(d,-edgeRuler);
    float over=j<.5?.046:.011;
    float bottom=j>5.5?H*9.:H+.124;
    float overlap=min(l+over,bottom-l);
    float border=min(d,overlap);
    if(border<-halfWidth)discard;
    float alpha=smoothstep(-halfWidth,halfWidth,border);
    vec3 v=normalize((transpose(camRot)*vec3(0.,0.,-camLens.x)+camAim)-localPos);
    vec3 n=normalize(faceNormal);
    vec2 micro=texture(etched,(slot+vec2(.0,blade*2.513))*vec2(.164,.371)).rg;
    float grain=micro.r;
    float polish=micro.g-.5;
    float bevel=max(.029,.70*footprint);
    float roll=exp(-max(.0,border)/bevel);
    float rib=abs(bottom-l);
    vec2 tangent=vec2(0.,l<H*.5?s:-s);
    if(d<overlap&&border<bevel*5.){
        vec2 delta=1./(mm*88.);
        vec2 dir=vec2(texture(title,tex-vec2(delta.x,.0)).r-texture(title,tex+vec2(delta.x,.0)).r,
                      texture(title,tex-vec2(.0,delta.y)).r-texture(title,tex+vec2(.0,delta.y)).r);
        if(dot(dir,dir)>.0001)tangent=normalize(dir);
    }
    n.xy+=.016*(micro-vec2(.5));
    n.y+=.016*sin(.62*slot.y+.095*x)+.052*polish;
    n.xy-=tangent*(.618*roll);
    n=normalize(n);
    vec2 hardware=rivet(vec2(slot.x,l-.53*H),14.03-.11*j);
    float stop=hardware.y;
    float onRim=1.-smoothstep(-.016,.024,d-overlap);
    float edge=roll*(.114+.886*onRim)+.36*hardware.x;
    vec3 coat=plated(n,v,localPos.xy,j,rib,grain,edge);
    coat=mix(coat,coat*.64+vec3(.003,.004,.012),stop);
    float shade=1.-.62*exp(-abs(l-.037)*8.)*(j>.5?.9:.05);
    coat*=shade*.53;
    float polished=exp(-max(border,.0)/max(.009,pitch*.45))*(.12+.88*onRim);
    float flow=exp(-abs((x+.48*slot.y+12.6-15.56*time))*.4);
    vec3 spectral=.42+.54*cos(tau*(vec3(.0,.21,.38)+time*.62-.23*dot(v,n)+.024*x));
    spectral=pow(max(spectral,vec3(.01)),vec3(2.));
    vec3 ribbon=vec3(.047,.132,.307)+spectral*.39;
    float shine=pow(max(.0,dot(n,v)),9.);
    if(j<.5){
        float leak=exp(-l*.56)*exp(-abs(x)*.063);
        float glancing=bell(x+.42*s+6.11-4.1*time,1.24);
        coat+=leak*(vec3(.038,.142,.451)+ribbon*.3)*(.24+.69*stroke);
        coat+=leak*vec3(.11,.25,.49)*glancing*.73;
    }
    float spot=pow(max(0.,cos(.133*x+.64*time+.17*s)),14.);
    coat+=ribbon*edge*(.073+.25*flow+.21*shine);
    coat+=vec3(.84,.94,1.24)*polished*(.037+.15*spot+.37*flow);
    coat+=hardware.x*(.041+.26*spot+.096*grain)*vec3(.42,.61,.89);
    float sheen=bell(x+slot.y*.43+.79*j-15.*time+8.8,.94);
    coat+=vec3(.4,.96,1.4)*sheen*polished*(.76+grain);
    float shape=smoothstep(.0,.86,clamp(gap-.05,.0,2.));
    vec2 projected=vec2(.55+.024*x,.36+.113*localPos.y*s);
    vec3 reflected=textureLod(summit,projected,3.3+2.6*grain).rgb;
    coat+=exp(-l*.61)*shape*reflected*reflected*vec3(.12,.25,.44)*(.41+.27*grain);
    if(direction==1)coat=mix(coat,coat.bgr*.46+vec3(.11,.29,.69),.38);
    if(direction==2){
        float caution=bell(x+.39*slot.y+13.-time*12.2,2.4);
        float glint=exp(-abs(border)/(.043+.235*pitch));
        coat+=vec3(.11,.42,.9)*glint*onRim*(.15+.46*caution);
    }
    color=vec4(coat,alpha);
}
