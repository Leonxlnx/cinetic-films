uniform sampler2D inkWords;
uniform float chatZoom;
uniform float chatScroll;
uniform float extinction;
// This is the backlight of the chat paper. It goes out in three stages.
// The first two leave the selected words lit. The last clears the white.
float shadowLine(float t){
    return -1264.+803.*soft(41.464,41.897,t)+460.*soft(41.802,42.303,t)
           +1536.*soft(42.236,42.914,t);
}
float bend(vec2 p){
    float dy=p.y+193.;
    return p.x+.078*p.y+.00033*dy*dy;
}
vec3 switchOff(vec3 bg,vec2 q,float t,float aa){
    if(t<41.464)return bg;
    if(t>42.914)return ink;
    float gate=shadowLine(t);
    float d=gate-bend(q);
    const float width=296.;
    vec3 surface=mix(bg,ink,soft(-.637*width,-.039*width,d));
    if(d<-.72*width||d>.473*width||extinction<.5)return surface;
    const vec2 pitch=vec2(22.,66.);
    vec2 grid=floor(q/pitch);
    vec2 center=(grid+.5)*pitch;
    float offset=gate-bend(center);
    float channel=mod(grid.x,3.);
    vec3 dye=channel<.5?red:(channel<1.5?green:blue);
    float drop=step(1.5,channel)*.18*width;
    float rise=soft(-.61*width,-.061*width,offset);
    float fall=soft(.357*width,-.238*width,offset+drop);
    float sd=rectDist(q-center,pitch*vec2(.418,.461),7.612);
    float strip=soft(.91*aa,-.91*aa,sd);
    float light=rise*fall*(.81*strip+.19*exp(-abs(sd)*.129));
    return surface+.805*light*bg*dye;
}
float maskWord(vec2 local,int id){
    vec2 uv=(local+vec2(160.,64.+128.*float(id)))/vec2(320.,256.);
    return textureLod(inkWords,uv,0).r/7.;
}
vec3 duet(vec3 bg,vec2 p,vec2 q,float t,float lens,float aa,vec2 c,float scroll,float visible){
    vec3 color=bg;
    vec2 tones=vec2(0.);
    float hue=0.;
    for(int i=0;i<2;i++){
        float a=float(i);
        float hit=41.719+a*.553;
        float turn=ease(41.779+a*.242,43.071+a*.161,t);
        float contact=pulse(hit+.074,.249,t)*soft(hit-.027,hit+.155,t);
        vec2 origin=vec2(c[i],936.-scroll)-vec2(960.,540.);
        vec2 end=i==0?vec2(-264.,-218.):vec2(151.,186.);
        float extend=(i==0?5.56:4.83);
        float velocity=sin(pi*turn);
        float z=mix(chatZoom,extend,turn)*(1.+.18*contact+.125*velocity);
        float tilt=(i==0?-.228:.213)*velocity;
        vec2 d=mix((p-origin)*lens,q-end,turn);
        d.y+=velocity*(a==0.?74.:-113.);
        vec2 uv=rotate(d,tilt)/z;
        if(abs(uv.y)>62. ||abs(uv.x)>153.)continue;
        float distance=maskWord(uv,i);
        float edge=aa/z;
        float alpha=soft(-edge,edge,distance);
        float onset=soft(37.062+.067*a,37.348+.067*a,t);
        float up=soft(-.187,.054,t-hit-uv.x*.065/(97.+45.*a)+.014);
        // The panel has gone dark at some letters before the second
        // attack. Keep the corresponding parts of green above the black.
        float reach=shadowLine(t)-bend(q);
        // Preserve the paper, then extinguish the subpixels in a narrow lane.
        float shield=soft(-174.,-132.,reach)*soft(163.,47.,reach);
        float clear=soft(-78.,-57.,reach);
        float hold=soft(-24.,-2.,distance*z);
        color=mix(color,mix(vec3(.995),ink,clear),shield*hold);
        up=max(up,.656*clear);
        vec3 dye=i==0?red:green;
        vec3 pigment=mix(vec3(.149,.157,.169),dye,up);
        color=mix(color,pigment,alpha*onset*visible);
        color+=.061*up*exp(-abs(distance)*.363)*dye;
        tones[i]=alpha*up;
    }
    return mix(color,gold,min(tones.x,tones.y));
}

