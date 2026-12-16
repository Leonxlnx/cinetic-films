// The return is scored into the third green leaf, in its own local frame.
// Offsets are measured in thirteenths of the width of the Tab codicon.
float centerline(vec2 p,vec2 a,vec2 b){
    return length(p-a-(b-a)*clamp(dot(p-a,b-a)/dot(b-a,b-a),0.,1.));
}
float dieStation(vec2 p){
    p.y=abs(p.y);
    float stem=centerline(p,vec2(-6.,0.),vec2(4.,0.));
    float arrow=centerline(p,vec2(4.,0.),vec2(.465,3.536));
    float stop=centerline(p,vec2(6.,0.),vec2(6.,4.5));
    return min(stem,min(arrow,stop))-.517;
}
vec3 microgeometry(vec3 value,vec3 silk,float x,float y,float group,float tone){
    float sec=time*60.;
    float hit=bell((sec-1.6)*.46);
    float at=(sec-5.)*.676-7.5;
    float fall=(1.-smoothstep(27.,67.,sec));
    vec2 uv=vec2((x-.478)*1.63-(y-.805)*7.08,(y-.805)*15.6*side)*13.;
    float sd=dieStation(uv);
    float aa=max(.012,.77*fwidth(sd));
    float fill=1.-smoothstep(-aa,aa,sd);
    vec2 tangent=vec2(dFdx(sd),dFdy(sd));
    float azimuth=dot(tangent,normalize(vec2(-.42,-.75)))/max(.001,length(tangent));
    float notch=1.-smoothstep(.055-aa,.145+aa,abs(sd));
    float lip=1.-smoothstep(.066-aa,.14+aa,abs(sd-.18));
    float bleed=exp(-max(0.,sd)*2.1);
    float guard=smoothstep(.15,.55,abs(tone))*(1.-smoothstep(.4,.99,aa));
    guard*=1.-smoothstep(.72,1.38,max(fwidth(uv.x),fwidth(uv.y)));
    guard*=.31+.69*(1.-smoothstep(41.,76.,sec));
    float swing=uv.x+.31*uv.y-at;
    float ribbon=bell(swing*.31);
    float glint=bell(swing*1.6);
    vec3 graphite=vec3(.014,.159,.089);
    vec3 iris=vec3(.26,.16,.68);
    vec3 scored=graphite+.10*value;
    if(study==2)scored=iris+vec3(.35,.34,.29)*(.64+.36*ribbon)*exp(-.37*uv.y*uv.y);
    if(study==3)scored=silk*.77+value*.21;
    if(study>3)scored=mix(scored,iris+vec3(.26,.17,.27)*glint,.94*ribbon);
    float depth=bell((sd+.19)*6.);
    scored=scored*(.72+.1*azimuth+.19*depth)+silk*(.12*ribbon+.091*glint);
    scored*=1.-.24*hit;
    float paper=clamp(azimuth,0.,1.)*lip+clamp(-azimuth,0.,1.)*notch;
    float rim=(.27+.54*ribbon+.47*glint)*paper;
    vec3 effect=value*(1.-bleed*.138*(1.-azimuth));
    effect=mix(effect,scored,fill);
    effect+=silk*(rim+.03*lip);
    effect*=1.-.12*(lip+notch)*(1.-paper);
    return mix(value,effect,guard);
}
vec3 leading(vec3 value,vec3 c,float y,float x,float os,float measured){
    float n=time*60.;
    float stamp=bell((n-1.5)*.51);
    // A gloss band follows the third crease. It meets the next bevel on 39
    // and reaches the centerline just as the iris paper appears.
    float where=1.003-.20*smoothstep(-7.,21.,n)-.82*smoothstep(22.,69.,n);
    float radius=.04+.132*smoothstep(22.,67.,n);
    float span=where-y+.34*(os-.41666);
    float zone=bell((os-.41666)*8.1)*(1.-smoothstep(43.,78.,n));
    float ridge=bell(((x-.74872)+.002)*115.);
    float sweep=bell((span+.068*(x-.74872))/radius);
    float hot=zone*sweep;
    float sparkle=zone*bell(span*61.);
    float pressure=bell((y-.806)*8.)*stamp*zone;
    vec3 ink=value*(1.-.09*pressure);
    ink+=c*(.125*hot+.48*ridge*hot+.056*sparkle+.079*pressure*ridge);
    // Material grain is fixed to the printed sheet, and disappears below
    // the sampling limit. No texture crawls across the inks.
    vec2 loc=vec2(364.*x,722.*y);
    float band=1.-smoothstep(.32,.68,max(fwidth(loc.x),fwidth(loc.y)));
    float fibre=noise(floor(loc))-.5;
    float phase=loc.x+.445*sin(loc.y*.13);
    float tooth=.5*cos(6.283*phase);
    ink+=zone*band*(.009*fibre+.008*tooth);
    return ink;
}
