// On the breakdown, keep the optical center of "You" locked to the button
// in the updated preview. The approval is pulled back in one clean exposure.
#include <mail>
#include <anchored>
uniform sampler2D titleMatte;
uniform sampler2D dayAfter;
uniform sampler2D decision;
float cutOfYou(vec2 pos){
    vec2 p=pos/1.52-vec2(212.847,0.);
    vec2 uv=(p+vec2(320.,168.))/vec2(640.,224.);
    vec2 val=textureLod(decision,uv,0.).rg;
    float d=unpackD(val)*15.;
    return max(1.52*d,sdBox(pos,vec2(98.,51.)));
}
void main(){
    float f=frame;
    vec2 p=(st-.5)*vec2(1920.,1080.);
    vec3 ivory=vec3(.996,.996,.993);
    float aa=.774*1080./size.y;
    vec2 anchor=vec2(-323.5274,.0);
    vec2 t=p-anchor;
    // The title reads on its baseline even when the passage through it starts.
    float gate0=curve(1881.,1899.,f,1.94);
    vec2 destination=proposal(f);
    float z=station(f);
    vec2 sync=mix(anchor,destination,gate0);
    t=p-sync;
    vec3 hand=textureLod(dayAfter,st,.0).rgb;
    float words=ss(1876.,1891.,f-.009*p.x);
    vec2 offset=vec2(.0,59.)*words*ss(-225.,-205.,p.x);
    vec3 paper=textureLod(titleMatte,st+offset/vec2(1920.,1080.),.0).rgb;
    paper=mix(paper,ivory,words*ss(-224.,-209.,p.x));
    if(p.x<-223.)paper=mix(paper,ivory,ss(1878.,1883.,f));
    float H=z*148./960.;
    float halfW=mix(105.,169.*H,gate0);
    float halfH=mix(55.,44.*H,gate0);
    float head=rr(t,vec2(halfW,halfH),mix(6.,44.*H,gate0));
    vec3 tone=mix(vec3(.026,.362,.98),vec3(.063,.44,1.),ss(halfH,-halfH,t.y));
    float print0=cover(cutOfYou(t/(1.-.29*gate0)),aa);
    float printed=ss(1858.,1881.,f);
    float dissolve=ss(1883.,1891.,f);
    float thin=cover(t.x-(halfW+2.)*(-1.+2.*printed),1.46);
    vec3 positive=mix(tone,one,print0*(1.-dissolve));
    float hinge=ss(1888.,1896.,f);
    vec2 adjusted=t*vec2(169./halfW,44./halfH);
    vec3 surface=buttonMark(tone,adjusted,1.,aa*169./halfW);
    float white=ss(.53,.937,surface.r);
    positive=mix(positive,one,white*hinge);
    float selected=cover(head,aa)*thin;
    paper=mix(paper,positive,selected);
    // Make the invitation first. Register its lower edge to the selected word.
    // Expose the card before any of the dark UI. Start with a rectangle on
    // white so only the contact shadow gives its lower edge away.
    vec2 front=p-destination+vec2(.0,338.*H);
    float overhang=rr(front,vec2(480.,460.)*H,36.*H);
    float penumbra=rr(front-vec2(.0,18.)*H,vec2(480.,460.)*H,36.*H);
    float approval=ss(1900.,1912.,f);
    float intro=ss(1890.,1903.,f);
    float paperShadow=.134*airy(max(penumbra,.0),38.*H)+.048*airy(max(penumbra,.0),H*8.);
    paper*=1.-intro*(1.-approval)*paperShadow*(1.-cover(overhang,aa));
    // The top edge of the printed image comes down as the greeting resolves.
    float inside=cover(overhang,aa);
    float lift=ss(1892.,1903.,f-.003*front.x);
    float banner=ss(1893.,1901.,f-.009*front.x);
    float show=front.y<80.*H?banner:lift;
    show=mix(show,ss(1896.,1899.,f),ss(86.,46.,abs(front.y/H-338.)));
    vec3 sheet=mix(paper,hand,show*inside);
    // Expand the dark edge as a clean rectangle from the four sides of the preview.
    float fan=curve(1900.,1916.,f,1.813);
    vec2 hWin=vec2(388.,219.);
    vec2 extent=mix(vec2(480.,460.)*H,hWin*z,fan);
    vec2 baseCenter=front+vec2(-70.,-54.)*z*fan;
    float back=rr(baseCenter,extent,mix(36.*H,19.*z,fan));
    float matte=cover(back,1.363*aa)*ss(1900.,1905.,f);
    vec3 base=mix(sheet,hand,matte);
    base=mix(base,hand,ss(1908.,1916.,f));
    base+=.005*(grain(gl_FragCoord.xy+f*.08)-.5);
    fragColor=vec4(base,1.);
}
