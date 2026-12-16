#version 330
/*reflectance*/
// The projected front, bevel, two cut walls, middle audio plane and the back.
// A common ray gives the engraving its occlusion where the camera tips down.
in vec2 vPoint;
out vec4 fragColor;
uniform sampler2D uWave;
uniform vec3 uOrigin,uRight,uDown,uDepth;
uniform vec4 uSlot;       // half aperture, depth, opening, finish
uniform vec4 uSweep;      // read head, travel, split, intensity
uniform vec4 uLight;      // insertion point, source, cue, bronze grade
uniform vec3 uTop,uBottom;

float hash12(vec2 p){
    vec3 n=fract(vec3(p.xyx)*.1031);
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
float lobe(float d,float w){float f=d/w;return exp2(-f*f);}
float box(vec2 p,vec2 radius,float r){
    vec2 d=abs(p)-radius+r;
    return length(max(d,vec2(.0)))+min(.0,max(d.x,d.y))-r;
}
float bar(vec2 center,float w,float h){
    float r=max(.0,min(w,h))*.5;
    return box(center,.5*vec2(w,h),r);
}
float ss(float d,float aa){return 1.-smoothstep(-.75*aa,.75*aa,d);}
float nearest(float x){return abs(x)-uSlot.x;}
void main(){
    mat2 plane=mat2(uRight.xy-vPoint*uRight.z,uDown.xy-vPoint*uDown.z);
    mat2 inv=inverse(plane);
    vec2 p=inv*(vPoint*uOrigin.z-uOrigin.xy);
    vec2 move=inv*((vPoint*uDepth.z-uDepth.xy)*uSlot.y);
    vec2 rear=p+move;
    vec2 chart=p+move*.65;
    vec2 pix=max(vec2(.01),fwidth(p));
    vec2 pixel=max(vec2(.01),fwidth(chart));
    float aa=max(pixel.x,pixel.y);
    float slot=uSlot.x;
    float edge=nearest(p.y)/pix.y;
    float backEdge=nearest(rear.y)/max(.01,fwidth(rear.y));
    float grain=hash12(floor(vPoint+vec2(36.,21.)))-.5;
    float fibre=hash12(floor(p*vec2(.075,.69)))-.5;
    float crossAt=p.x-uLight.y;
    float wrist=lobe(crossAt+.24*p.y,504.);
    float lamp=lobe(crossAt+.26*p.y,155.);
    float glint=lobe(p.x-uLight.x,62.)*uLight.z;
    float shoulder=lobe(p.x-uLight.x,315.)*uLight.z;
    float depth=uSlot.y;
    float handoff=uSlot.w;
    float side=sign(p.y);
    float away=max(.0,edge);
    float inside=max(.0,-edge);
    float bevel=lobe(edge-1.6,1.7);
    float rim=exp2(-abs(edge-1.1)*.178);
    float slip=exp2(-away*.021);
    float decay=1.-handoff;
    vec2 radial=(vPoint-vec2(960.,540.))/vec2(1460.,1030.);
    float vignette=clamp(1.-dot(radial,radial)*.62,.0,1.);

    // Keep the five-bar signal attached to the inset while the camera moves.
    float pitch=2060./285.;
    float index=floor((chart.x+90.)/pitch);
    float at=(index+.5)*pitch-90.;
    float u=.056+.86*(index+.5)/285.;
    vec2 signal=textureLod(uWave,vec2(u,.0),.0).rg;
    vec2 warmth=textureLod(uWave,vec2(u,.18),.0).rg;
    float band=mix(warmth.r,warmth.g,.5+.5*side);
    float zone=1.-smoothstep(uSweep.y-186.,uSweep.y,abs(at-uLight.x));
    float energy=zone*uSweep.w;
    float played=ss(chart.x-uSweep.x,max(.01,pixel.x));
    float catchment=lobe(chart.x-uSweep.x,57.);
    float power=energy*(.46+.47*played+.29*catchment);
    float field=smoothstep(.03,1.,.51+sin(.0024*(p.y+700.*uSlot.z))*.11+wrist*.54-side*.052);
    vec3 face=mix(vec3(.096,.093,.092),vec3(.192,.168,.162),field)*(.69+vignette*.31);
    face+=wrist*vec3(.068,.056,.046);
    face+=vec3(.143,.070,.041)*slip*(.32+.54*wrist+.31*shoulder);
    face+=vec3(.184,.082,.051)*power*band*exp2(-away*.042);
    face+=bevel*(.23+.32*wrist+.119*side+.31*glint)*vec3(.84,.5,.34);
    face+=rim*(lamp*.64+glint*.56)*vec3(.82,.55,.31);
    face+=(grain*.013+fibre*.009)*(1.-.7*uLight.w);
    face=mix(face,vec3(.112,.111,.108),handoff);
    float backTilt=mix(.5+.5*rear.y/max(10.,slot),.5+.5*p.y/max(10.,slot),uLight.w);
    vec3 inner=mix(uTop,uBottom,smoothstep(.0,1.,backTilt));
    inner*=.77+.23*vignette;
    inner+=vec3(.039,.032,.018)*lamp*decay;
    inner+=energy*(.051+.16*catchment)*vec3(.76,.38,.16);
    float castShade=exp2(-inside*.086);
    float deep=exp2(-inside*.0157);
    inner*=1.-decay*clamp(castShade*(.45-.29*side)+deep*.254,.0,.93);
    inner+=grain*.018*decay;
    inner+=vec3(.165,.102,.069)*rim*decay;

    // Project the vertical cut. The intersection parameter is the fraction
    // of the way from the front of the coating into the actual recess.
    float denom=move.y;
    float wall=abs(denom)<.001?1.:clamp((sign(rear.y)*slot-p.y)/denom,.0,1.);
    float wallX=p.x+move.x*wall;
    float ridges=hash12(floor(vec2(wallX*.82,wall*depth*.21)))-.5;
    float cutSpec=lobe(wall-.061,.084)+.4*lobe(wall-.913,.13);
    vec3 blade=mix(vec3(.258,.116,.087),vec3(.105,.068,.064),smoothstep(.07,.87,wall));
    blade+=lamp*vec3(.17,.072,.036);
    blade+=vec3(.233,.108,.041)*power*band*(.43+.58*wall);
    blade+=ridges*.015+cutSpec*vec3(.316,.176,.093)*(.34+.68*wrist+glint);
    blade=mix(blade,inner*.83,uLight.w);
    float wallVisible=smoothstep(-.64,.64,backEdge)*smoothstep(.12,1.36,depth);
    inner=mix(inner,blade,wallVisible*decay);

    // Split the positive and negative faces at the real zero crossing. This
    // opens a clear unprinted interval in the centre before the review line.
    float height=max(.1,slot-.5*abs(move.y)-2.);
    float split=uSweep.z;
    float offset=height*split*.923;
    vec2 level=signal*height*.854*(zone+.11*sin(zone*3.14159265))*(1.-split*.64);
    float cy=chart.y-.15*move.y;
    float cx=chart.x-at;
    float bw=pitch*.694;
    float joined=bar(vec2(cx,cy-.5*(level.g-level.r)),bw,level.r+level.g);
    float top=bar(vec2(cx,cy+offset+.5*level.r),bw,level.r);
    float bottom=bar(vec2(cx,cy-offset-.5*level.g),bw,level.g);
    float d=mix(joined,min(top,bottom),smoothstep(.0,.083,split));
    float reveal=ss(d,aa)*uSweep.w*smoothstep(.0,.17,zone);
    reveal*=ss(nearest(chart.y),aa)*step(.0,index)*step(index,284.);
    float groove=exp2(-abs(d)*.149)*power;
    float roundness=clamp(.5+cx/bw,.0,1.);
    vec3 silk=mix(vec3(.726,.285,.157),vec3(1.,.643,.422),played);
    silk*=.72+.44*smoothstep(.07,.77,roundness);
    silk+=vec3(.129,.092,.057)*lobe(roundness-.638,.13);
    silk+=vec3(.135,.119,.078)*catchment;
    silk=mix(silk,vec3(1.,.794,.525),.58*split);
    float hair=ss(abs(chart.x-uSweep.x)-1.95,pixel.x)*ss(abs(cy)-height*.934,pixel.y);
    hair*=uSweep.w*(1.-smoothstep(.0,.39,split));
    inner+=vec3(.129,.061,.036)*groove;
    inner=mix(inner,silk,reveal);
    inner=mix(inner,reflectance(inner),reveal);
    inner=mix(inner,vec3(1.,.914,.792),hair);
    vec3 col=mix(inner,face,smoothstep(-.64,.64,edge));
    fragColor=vec4(col,1.);
}

