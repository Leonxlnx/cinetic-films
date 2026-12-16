// A pale physical stage and a long black flag. The plane folded about
// floorZ has its own object raster. That pass is sampled only for wide
// camera views. The reflection falls off with true contact distance.
uniform float laminate;
uniform sampler2D bounced;
uniform sampler2D bounceDepth;
vec3 reflectFloor(vec3 base,vec3 ray,float distance){
    if(laminate<=0. || ray.z>-.005)return base;
    float cosine=max(.0001,dot(ray,-ez));
    float plane=distance*cosine;
    float depth=sceneDepth(texture(bounceDepth,uv).r);
    float gap=max(0.,depth-plane);
    float radius=sx*min(28.,1.5+gap*.38);
    float fres=.047+.36*pow(1.-abs(ray.z),4.);
    vec2 step0=vec2(.7568,.65364);
    vec3 glass=vec3(0.);
    float energy=0.;
    for(int i=0;i<16;++i){
        float r=sqrt((float(i)+.9)/16.);
        vec2 st=uv+step0*r*radius/res;
        vec4 c=texture(bounced,st);
        float gap=max(0.,sceneDepth(texture(bounceDepth,st).r)-plane);
        float weight=step(.02,c.a)*exp(-gap*.021);
        glass+=c.rgb*c.rgb*weight;
        energy+=weight;
        step0=mat2(-.73737,.67549,-.67549,-.73737)*step0;
    }
    float strength=min(1.,energy/16.*fres*laminate);
    if(strength<.00005)return base;
    return sqrt(max(vec3(.0),mix(base*base,glass/max(.00001,energy),strength)));
}
vec3 laminateFloor(vec3 p,vec3 ray,float d,float shadow,float fleck){
    // Key falling across a single continuous tabletop. A broad return card
    // behind it keeps the eye on the product once the foreground is lit.
    vec2 q=p.xy;
    float far=smoothstep(23.,352.,q.y);
    float back=1.-smoothstep(.0,.13,-ray.z);
    float suede=tile(q*1.6)*.005+fleck;
    float falloff=.69+.39*exp(-sq(length((q-vec2(-24.,-61.))*vec2(.84,.72))/191.));
    float key=keyWindow(vec3(q,p.z));
    float portal=.66+.34*key;
    float flag=1.-.55*smoothstep(18.,162.,q.x+q.y*.71-14.);
    vec3 paper=ground*(vec3(.48,.44,.397)+vec3(.68,.676,.691)*key);
    vec3 lit=paper*falloff*mix(.871,1.,flag);
    lit+=vec3(.085,.085,.091)*far*portal;
    vec3 charcoal=vec3(.016,.017,.021)*(.33+key*1.18)*flag;
    charcoal+=vec3(.067,.068,.071)*exp(-sq(length((q-vec2(-64.,12.))*vec2(.72,.79))/161.))*key;
    vec3 color=mix(lit,charcoal,photo.w);
    color=mix(color,mix(ground*.61,vec3(.03,.033,.039),photo.w),back*.82);
    vec2 toGrip=(q-vec2(-46.,-4.))*vec2(1.,.80);
    color*=1.-min(.978,shadow*(.83+.24*key));
    color+=grip*.062*exp(-sq(length(toGrip)/27.))*surface.x*key;
    color*=1.+suede;
    return reflectFloor(toDisplay(color),ray,d);
}

