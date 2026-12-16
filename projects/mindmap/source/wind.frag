/* Thirty-one narrow shutters on each line pivot. Each hinge covers the
   material handoff from the active glyph to the backlit subpixel. */
uniform sampler2D inkWords;
float maskWord(vec2 local,int id){
    vec2 uv=(local+vec2(160.,64.+128.*float(id)))/vec2(320.,256.);
    return textureLod(inkWords,uv,0).r/7.;
}
void main(){
    float t=time;
    vec2 q=paper();
    float align=ease(45.277,46.585,t);
    float spinUp=ease(44.121,45.149,t);
    float coil=ease(44.105,45.9,t);
    float orbit=spinUp*(1.-align);
    float zoom=1.+.82*ease(45.16,46.423,t);
    vec2 p=rotate(q,-.452*orbit)/zoom;
    float focus=1.+orbit*(p.x*.0004337-p.y*.000158);
    p/=focus;
    float aa=.84*(1920./size.x);
    vec2 channels=vec2(0.);
    float scatter=0.;
    vec3 clear=ink;
    for(int j=0;j<2;j++){
        float k=float(j);
        float flip=k*2.-1.;
        float z=j==0?5.56:4.83;
        vec2 origin=j==0?vec2(-264.,-218.):vec2(151.,186.);
        float center=mix(origin.x,0.,spinUp);
        float limit=j==0?91.:130.;
        float span=mix(z*limit,1340.,spinUp);
        float u=(p.x-center)/span;
        float offset=44.028+k*.169;
        float phase=soft(offset,offset+.693,t-(.216-.023*flip)*u*flip);
        float angle=p.x*(.00334-.00211*align)-2.84+coil*5.79;
        float roll=sin(angle),rise=cos(angle);
        float spine=mix(origin.y,flip*roll*177.,spinUp)*(1.-align);
        float height=mix(z*54.,(202.+align*176.)*(.105+.893*sqrt(rise*rise+.014)),spinUp);
        height=mix(height,374.,align);
        float count=31.;
        float index=(u*.5+.5)*count;
        float mid=floor(index)+.5;
        float slot=index-mid;
        float film=cos(phase*pi);
        float width=(.5-.042*phase)*max(abs(film),.026);
        float pillar=(abs(slot)-width)*2.*span/count;
        float position=(p.y-spine)/height;
        float xg=(mid+slot/max(abs(film),.085))/count*2.-1.;
        vec2 coord=vec2(xg*limit,position*54.);
        float glyph=max(-maskWord(coord,j),abs(coord.y)-60.)*z;
        if(abs(coord.x)>151.)glyph=350.;
        float face=(abs(position)-.89)*height;
        float rounding=phase*(14.+13.*orbit);
        vec2 bevel=vec2(face,pillar)+vec2(rounding);
        float corner=length(max(bevel,vec2(0.)))-rounding+min(max(bevel.x,bevel.y),0.);
        float lit=phase>.5?max(face,corner):glyph;
        float outer=(abs(u)-1.)*span;
        float dist=mix(max(outer,lit),max(lit,max(outer,pillar)),soft(.065,.19,phase));
        float w=aa/(zoom*focus);
        float surface=soft(w,-w,dist);
        float ratio=slot/max(width*2.,.01);
        float cap=cos(ratio*3.114);
        float highlight=exp(-pow(abs((ratio+.41)/.064),2.));
        float light=.761+.119*rise*flip+.13*sin(phase*pi)+.117*cap+.118*highlight;
        light=mix(light,.98-.074*cap,align);
        float core=mix(1.,light,phase);
        float glow=exp(-abs(dist)*.096);
        channels[j]=sat(surface*core+glow*.102);
        scatter+=glow*.031+phase*surface*highlight*.079;
        vec3 dye=j==0?red:green;
        clear=mix(clear,dye,surface);
        clear+=.061*exp(-abs(glyph/z)*.363)*dye;
    }
    vec3 col=mix(clear,screen(channels)+scatter,soft(43.554,43.941,t));
    col=mix(col,apertureMatch(q.x,1.,aa),soft(46.43,46.639,t));
    expose(col);
}

