// Distances use the radius of the standby button as the unit.
// Arc fit and endpoints measured against the support guide's app screenshot.
float hook(vec2 p){
    p=p*108.+vec2(17.442,-7.2);
    vec2 h=vec2(p.x+p.y,p.y-p.x)*.707106781187;
    const float r=34.697;
    float arm=h.y>.0?35.206:14.167;
    float d=h.x<.0?abs(length(h)-r):length(vec2(max(.0,h.x-arm),abs(h.y)-r));
    return (d-11.254)/108.;
}
float logotype(vec2 p){return min(hook(p),hook(-p));}
float roundDistance(vec2 p,vec2 halfSize,float r){
    vec2 q=abs(p)-halfSize+r;
    return min(max(q.x,q.y),0.)+length(max(q,0.))-r;
}
const vec2 viewport=vec2(440.,954.);
const vec2 logoCenter=vec2(220.,419.5);
const float px=1./108.;
vec2 device(vec2 p){return logoCenter+p*vec2(108.,-108.);}
float screenDistance(vec2 p){return roundDistance(device(p)-viewport*.5,viewport*.5,66.)*px;}

