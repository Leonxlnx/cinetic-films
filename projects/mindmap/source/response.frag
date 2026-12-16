/* The selected Yellow remains on screen. Only the surrounding note and
   the type size change as we arrive at the associated NotebookLM prompt. */
uniform sampler2D graphType;
uniform sampler2D replyBody;
uniform sampler2D replyHead;
uniform vec3 centers;
const vec3 fog=vec3(.9333,.941,.9725);
const vec3 mint=vec3(.646,.887,.826);
const vec3 textInk=vec3(.104,.110,.116);
float graphText(vec2 p,float k){
    vec2 uv=vec2(p.x+150.,p.y+40.+80.*k)/vec2(300.,560.);
    float mask=step(abs(p.x),130.)*step(abs(p.y),32.);
    return texture(graphType,uv).r*mask;
}
float onRect(vec2 p,vec2 size,float r,float a){return soft(a,-a,rectDist(p,size*.5,r));}
vec3 chat(vec2 q,float t,float aa,float scroll){
    vec3 outc=vec3(1.);
    float k=ease(33.825,34.806,t);
    float open=ease(33.826,34.702,t);
    float title=soft(34.15,34.77,t);
    vec2 field=q+vec2(960.,540.);
    float aside=(.49+.32*sin(q.y*.00386+t*.85));
    vec3 margin=mix(vec3(.813,.874,1.),vec3(.708,1.,.817),aside);
    float shade=exp(-abs(abs(q.x)-862.)/25.)*.166*soft(-512.,-404.,q.y);
    vec2 panel=field-vec2(960.,1570.);
    float surface=onRect(panel,vec2(1740.,3040.),55.,aa);
    vec3 edge=mix(margin-shade,vec3(1),surface);
    outc=mix(outc,edge,open);
    vec2 prompt=field+vec2(0.,scroll);
    float fixedPart=soft(233.-aa,233.+aa,field.y);
    vec2 boxHalf=mix(vec2(130.848,74.)*8.48*.5,vec2(752.,215.),open);
    vec2 boxCenter=mix(vec2(960.,540.),vec2(1002.,522.),open);
    float rounding=mix(84.8,55.,open);
    vec2 px=prompt-boxCenter;
    if(min(px.x,px.y)>0.)rounding*=1.-open;
    float boxD=rectDist(px,boxHalf,rounding);
    float isFill=soft(aa,-aa,boxD);
    vec3 wire=vec3(.627,.627,.922);
    vec2 chart=q/8.48+vec2(929.424,-119.);
    float f=sat((chart.x-627.696)/229.304);
    float dy=chart.y+119.*f*f*(3.-2.*f);
    float tangent=-119.*6.*f*(1.-f)/229.304;
    float perp=abs(dy)*inversesqrt(1.+tangent*tangent);
    float edgeDist=chart.x-857.+64.*ease(33.78,34.21,t);
    float edgeWidth=.815*(1920./size.x)/8.48;
    float connector=soft(edgeWidth+1.245,1.245-edgeWidth,max(perp,edgeDist+1.23));
    outc=mix(outc,wire,connector);
    outc=mix(outc,mix(mint,fog,k),isFill*mix(1.,fixedPart,open));
    float textz=mix(8.48,2.375,k);
    vec2 textp=mix(vec2(960.,540.),vec2(centers.x,521.),k);
    vec2 loc=(prompt-textp)/textz;
    float word=graphText(loc,4.);
    float lustre=soft(34.04,34.54,t)*soft(36.41,35.88,t);
    float along=.5+loc.x/91.+.4*sin(5.*t);
    vec3 wash=mix(vec3(.14,.46,.812),vec3(.167,.647,.445),sat(along));
    vec3 color=mix(textInk,mix(vec3(.216,.363,.687),wash,lustre),k);
    outc=mix(outc,color,word*mix(1.,fixedPart,open));
    vec2 uv=(field-vec2(111.,68.))/vec2(420.,152.);
    vec4 hd=texture(replyHead,uv);
    outc=over(outc,hd*title);
    float rule=soft(1.7+aa,1.7-aa,abs(field.y-234.))*surface;
    outc=mix(outc,vec3(.856,.862,.875),rule*title);
    vec2 st=(prompt-vec2(.0,276.))/vec2(1920.,1216.);
    vec4 body=texture(replyBody,st);
    float line=sat((prompt.y-364.)/327.);
    float write=soft(-.17,.03,t-34.52-line*.146-.125*field.x/1920.);
    // Let the final w clear its comma before the rest of the line prints.
    if(prompt.y>464.){
        float delay=prompt.y<572.?0.:.066;
        write=soft(-.08,.06,t-34.75-delay-.127*field.x/1920.);
    }
    float row=floor((prompt.y-875.)/125.);
    float passage=t-37.304-min(row,2.4)*.249;
    float uncover=soft(-.18,.075,passage-.214*field.x/1920.);
    body*=prompt.y<800.?write:uncover;
    outc=over(outc,body*fixedPart);
    for(int i=0;i<3;i++){
        float f=float(i);
        float st=(t-34.67)*1.14-f*.099;
        float on=pulse(.25,.171,fract(st));
        float vis=soft(34.63+f*.08,34.96+f*.08,t)*soft(37.237,36.926,t);
        vec2 dot=vec2(216.+54.*f,879.-10.*on);
        float bead=soft(aa,-aa,length(prompt-dot)-17.);
        outc=mix(outc,vec3(.874-.236*on),vis*bead);
    }
    return outc;
}
void main(){
    float t=time;
    vec2 q=paper();
    float aa=.84*1920./size.x;
    float pan=ease(36.983,38.076,t);
    // Keep prompt and answer in the same frame up to the guitar accent.
    float settle=ease(38.713,39.738,t);
    float scroll=32.0*pan+(chatScroll-32.0)*settle;
    float follow=236.0*(pan-settle);
    float lean=ease(41.47,43.159,t);
    float z=1.+.135*sin(pi*lean);
    vec2 p=q/z;
    p.y-=lean*151.;
    p.y+=follow;
    vec3 base=chat(p,t,aa/z,scroll);
    vec3 col=switchOff(base,q,t,aa);
    float visible=soft(37.079,37.379,t);
    if(visible>0.)col=duet(col,p,q,t,z,aa,centers.yz,scroll,visible);
    expose(col);
}

