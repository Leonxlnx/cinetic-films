// The art on the invitation. All measurements here are in screen pixels at design size.
// Photographic response for the high-intensity edge of the graphic.
vec3 shoulder(vec3 v){
    return min(v,vec3(.69))+.31*(one-exp(-max(vec3(.0),v-.69)/.31));
}
float ribbon(float x,float y,float t,float w){
    // Several frequencies of light through an angular aperture. Integrate the narrowest
    // shafts over a finite sampling interval to avoid temporal shimmer at phone size.
    vec2 k=vec2(x*w,y);
    vec2 h=floor(k);
    vec2 uv=fract(k);
    vec4 cell=textureLod(salt,(h+.5)/256.,0.);
    float shape=.051+.298*cell.y;
    float q=uv.x-(.14+.7*cell.x);
    float fade=sq(4.*uv.y*(1.-uv.y));
    return (airy(q,shape)*.73+.27*airy(q,shape*2.7))*fade*pow(cell.z,2.5);
}
vec3 nearDawn(vec2 p,float f,float reveal,float px,float air){
    float shifted=(f-900.)*.0111;
    vec2 v=p-vec2(55.,1501.);
    float r=length(v);
    float d=r-1166.;
    float a=atan(v.x,-v.y);
    float t=.1+.83*ss(874.,995.,f);
    float noon=gauss((p+vec2(160.,-6.))/vec2(1130.,480.));
    vec3 base=vec3(.018,.035,.092);
    vec3 zenith=vec3(.029,.069,.157);
    vec3 deep=vec3(.036,.202,.391);
    float big=nv(vec2(a*13.7-1.6,d*.0037)+.33*vec2(1.,-.73)*shifted);
    float dust=nv(vec2(a*57.-1.6,d*.0098)-.25*vec2(1.,1.3)*shifted);
    float fold=nv(vec2(a*6.6-1.6,d*.005)-.525*vec2(-1.,1.4)*shifted);
    float density=clamp(.24+.87*big+.34*dust+.27*fold,.2,1.3);
    vec3 sky=mix(base,zenith,.906*gauss((p-vec2(0.,-282.))/vec2(1180.,759.)));
    sky+=noon*vec3(.014,.019,.081);
    sky+=vec3(.027,.113,.142)*gauss((p-vec2(-311.,-57.))/vec2(628.,239.))*density;
    sky+=vec3(.017,.041,.087)*gauss((p-vec2(-632.,-352.))/vec2(402.,148.))*density;
    sky+=vec3(.029,.296,.369)*bell(d,334.)*bell(a,.665)*(.645+.27*big);
    sky-=.038*vec3(.195,.91,.917)*gauss((p+vec2(.0,36.))/vec2(682.,144.));
    float glow=gauss(vec2((a-.035)/.568,d/204.));
    float sun=ss(875.,907.,f);
    float spine=bell(a+.51-.988*t,.111);
    vec3 fil=vec3(.27,.861,1.);
    if(d>-5.&&d<1055.){
        float key=2.1+shifted;
        float w1=nv(vec2(a*194.+21.4,d*.0022-key*.43));
        float w2=nv(vec2(a*777.-17.34,d*.0020-key*.344));
        float w3=nv(vec2(a*114.+12.1,d*.0071-key*.61));
        float bend=.0153*sin(a*12.7-d*.0013-.9*key);
        float beam=pow(max(.0,.454*w1+.263*w2+.283*w3),2.72);
        float line=ribbon(a,d*.0032+.983-.467*key,key,470.);
        line+=ribbon(a+.031,d*.00274+.321-.614*key,key,719.)*.58;
        line+=ribbon(a,d*.00215+3.71-.351*key,key,231.)*.77;
        float blade=nv(vec2(a*39.4-3.1,d*.0022-key*.66));
        float flare=(.19+.57*blade+.15*spine);
        
        float wash=win(-6.,46.,266.,740.,d);
        float fine=(.049+.69*line+beam*1.72)*flare*glow;
        float source=ss(.0,-8.,d);
        sky+=fil*fine*wash*(.71+.38*spine);
        sky+=vec3(.065,.189,.285)*pow(blade,3.54)*bell(d,315.);
        sky+=vec3(.137,.331,.358)*glow*bell(d,97.);
        sky+=vec3(.419,.77,.94)*airy(d,26.)*(.44+.56*glow);
    }
    vec3 disk=vec3(.006,.013,.036);
    float inside=airy(d,76.);
    disk+=vec3(.021,.107,.18)*inside*(.42+.58*glow);
    disk+=vec3(.0,.08,.19)*airy(d,14.);
    disk+=vec3(.033,.15,.286)*bloom(d,164.)*spine;
    float aa=max(.81,px*.79);
    vec3 out0=mix(disk,sky,ss(-aa,aa,d));
    vec3 pure=vec3(.723,.934,1.);
    float front=airy(d,2.08+px*.36)+.698*airy(d,6.);
    out0+=pure*front*(.27+.79*glow+.72*spine);
    out0+=vec3(.073,.25,.375)*airy(d,12.)*(.42+glow*.92);
    out0+=vec3(.21,.56,1.)*spine*bloom(d,89.)*.22;
    float bead=bell(f-909.,7.14);
    float x0=mix(-675.,698.,curve(885.,947.,f,1.81));
    vec2 pin=vec2(v.x-x0,d);
    out0+=bead*vec3(.52,.94,1.)*.61*gauss(pin/vec2(152.,96.));
    out0+=bead*one*1.27*gauss(pin/vec2(52.,24.));
    return out0;
}
