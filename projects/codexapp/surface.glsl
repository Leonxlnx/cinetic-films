// Filters and clips in physical pixels, composites in linear light.
in vec2 at;
in vec2 metric;
in vec2 pt;
flat in vec4 paint0;
flat in vec4 material;
flat in vec4 select0;
flat in vec4 polish;
flat in vec2 halfbox;
flat in vec4 location;
uniform sampler2D letters;
uniform sampler2D tile;
out vec4 outPixel;
float roundRect(vec2 p,vec2 size,float r){
    vec2 d=abs(p)+r-size;
    return min(.0,max(d.x,d.y))+length(max(vec2(0.),d))-r;
}
float normcdf(float x){
    // Smooth tail to 2.7 standard deviations without a harsh cut.
    return .5-.5*tanh(.798*x+.03568*x*x*x);
}
float cover(float dist,float width){
    float slope=1920./size.x;
    float ss=(.62+.23*abs(fwidth(dist)/slope-1.))*slope;
    float sharp=smoothstep(-ss,ss,-dist);
    if(width<=.1)return sharp;
    float blur=normcdf(dist/max(.01,width));
    return mix(sharp,blur,smoothstep(.15,.83,width/slope));
}
vec3 sky(vec2 uv,float shift,float mixin){
    vec2 v=uv-vec2(.5,.53);
    vec2 q=rot(v,shift*.07-.34);
    q.y+=.091*sin(q.x*3.47+shift)+.04*shift;
    float frost=bell((q.y+.068+.4*q.x)/.32);
    float ice=bell((q.x+.26)/.234)*bell(q.y/.51);
    float column=bell((q.x*.64+.23*q.y+.37)/.28);
    float disk=bell((q.y-.48*q.x-.33)/.39);
    float light=bell((q.x+.19-shift*.082)/.41)*bell((q.y+.12)/.671);
    vec3 neutral=vec3(.785,.859,.99);
    vec3 dark=vec3(.035,.106,.54);
    vec3 low=vec3(.169,.146,.78);
    vec3 end=mix(dark,low,.5-.5*cos(uv.x*3.1));
    end+=vec3(.18,.25,.38)*frost;
    end+=vec3(.17,.18,.23)*column;
    end+=vec3(.29,.32,.282)*disk*light;
    end+=vec3(.12,.23,.26)*ice;
    end+=vec3(.042,.014,.17)*bell((q.x-.42)/.24);
    vec3 base=neutral-vec3(.051,.031,.009)*frost+vec3(.11,.091,.053)*disk;
    base+=vec3(.05,.037,.021)*column;
    return mix(base*.986,exposure(end),mixin);
}
void main(){
    vec2 clipd=min(pt-select0.xy,select0.zw-pt);
    if(min(clipd.x,clipd.y)<0.)discard;
    float type=material.x;
    float blur=material.z;
    vec3 ink=paint0.rgb;
    float a=paint0.a;
    vec2 uv=metric/(max(halfbox,vec2(.002))*2.)+.5;
    if(type==0.){
        float r=min(material.y,min(halfbox.x,halfbox.y));
        float d=roundRect(metric,halfbox,r);
        if(material.w>0.)d=abs(d+material.w*.5)-material.w*.5;
        a*=cover(d,blur);
        if(polish.w>.0){
            float shine=.84*bell((d+1.6)/1.4);
            float where=bell((uv.x-.151+.472*uv.y-polish.y)/.22);
            vec3 tint1=vec3(.025,.109,.232)*where;
            float rim=exp(min(0.,d)*.164);
            ink+=(shine*(.17+.77*where)+rim*.137)*polish.w;
            ink+=tint1*polish.w;
        }
    }else if(type==1.){
        vec2 dep=vec2(textureSize(letters,0));
        float bias=blur-.41;
        float mip=texture(letters,at,bias).r;
        // A little gamma compensation for small dark strokes on a bright screen.
        a*=mip+max(0.,.61-ink.y)*mip*(1.-mip)*.83;
    }else if(type==2.){
        vec4 logo=texture(tile,at,-.17);
        ink=rgb(logo.rgb);
        a*=logo.a;
    }else if(type==3.){
        ink=sky(uv,material.y,material.w);
    }else if(type==4.){
        float rad=length(metric);
        float falloff=bell(rad/max(.1,halfbox.x*.42));
        a*=falloff;
    }else if(type==5.){
        vec2 axis=rot(metric,material.y)/max(halfbox,vec2(1.));
        float glow=bell(axis.x*2.7)*bell((axis.y-.27*sin(axis.x*2.3))/.65);
        a*=glow;
    }
    if(polish.z!=0.&&type!=3.){
        float axis=.66*pt.x/1920.+.21*pt.y/1080.;
        float strip=bell((axis-polish.y)/.046);
        float flash=bell((axis-polish.y+.018)/.012);
        ink+=vec3(.28,.65,.99)*polish.z*(strip+.73*flash);
    }
    outPixel=vec4(max(vec3(.0),ink),sat(a));
}
