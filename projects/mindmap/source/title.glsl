/* Editorial color key between the saved map and its opening node.
   Both ends use the very same Google Sans atlas and the actual title size. */
uniform sampler2D graphType;
uniform float titleLight;
float graphText(vec2 p,float k){
    vec2 uv=vec2(p.x+150.,p.y+40.+80.*k)/vec2(300.,560.);
    float mask=step(abs(p.x),130.)*step(abs(p.y),32.);
    return texture(graphType,uv).r*mask;
}
vec3 registration(vec2 p){
    float letter=graphText(p,0.);
    vec3 channel=p.x<-72.352?red:p.x<-46.384?green:p.x<-24.336?vec3(.195,.417,1.):ivory;
    return mix(ink,channel,letter);
}
vec3 registerRoot(vec3 col,vec2 p,vec2 q,float zoom,float t){
    if(titleLight<.5 || t>=23.728)return col;
    float aa=.84*(1920./size.x)/zoom;
    float on=ease(22.058,22.537,t);
    float arc=ease(22.423,23.682,t);
    float a=sin(pi*arc);
    // Pass the three lit letters in their reading order. The node
    // note lands as the first s begins to turn from white to ink.
    vec2 offset=vec2(158.*arc-111.664*(1.-on),0.);
    vec2 halfbox=vec2(111.664*on,37.*soft(.0,.13,on));
    halfbox+=vec2(619.,341.)*arc*arc;
    float rounding=min(10.+a*73.,halfbox.y);
    float edge=rectDist(p-offset,halfbox,rounding);
    // At halfway, a 50% blend makes light type on black indistinct.
    // Move the opaque lilac surface instead, exposing one edge at a time.
    float open=soft(aa,-aa,edge)*soft(.0,.052,on);
    vec3 bg=registration(p);
    vec3 trace=mix(vec3(.337,.305,.975),vec3(.703,.797,1.),sat(.54+p.x*.0046));
    float glow=exp(-abs(edge)*.219)*.153*a;
    return mix(bg+glow*trace,col,open);
}
vec3 carriedTitle(vec3 col,vec2 focus,vec2 q,float mask,float isolate,float t){
    if(t<20.931)return col;
    vec2 p=focus*(32./17.);
    float type=graphText(p,0.);
    float swap=soft(21.04,21.39,t)*mask;
    col=mix(col,mix(vec3(1),vec3(.104,.110,.116),type),swap);
    if(titleLight<.5)return col;
    float pivot=ease(21.018,21.931,t);
    float reach=-1200.+2400.*pivot;
    float veil=soft(-63.,63.,reach-q.x-.189*q.y);
    vec3 tip=vec3(.391,.277,.973)*.21*exp(-abs(reach-q.x-.189*q.y)*.021);
    return mix(col,registration(p)+tip,veil);
}

