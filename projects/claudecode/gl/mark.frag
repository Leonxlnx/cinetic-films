#version 330
// The live relief appears inside the exact silhouette of the vector brand mark.
// The last frame of the reveal uses the same opaque ink as the final hold.
in vec2 vPoint;
out vec4 fragColor;
uniform sampler2D uPicture,uMark;
uniform vec4 uLogo;    // position, size, thickness
uniform vec4 uSurface; // live fill, shade, illumination x, exposure
uniform vec3 uPaper,uInk;
uniform vec2 uOutput,uExtent;
uniform vec4 uExposure;
uniform vec2 uOptical; // mask mip bias, square root of aperture sample count
float hash12(vec2 p){
    vec3 n=fract(vec3(p.xyx)*.1031);
    n+=dot(n,n.yzx+33.33);
    return fract((n.x+n.y)*n.z);
}
float silhouette(vec2 uv,float lod){
    vec2 d=abs(uv-.5)-.5;
    if(max(d.x,d.y)>.0)return .0;
    return textureLod(uMark,uv,lod).r;
}
float averageCoverage(vec2 glyph,vec2 fit,float lod,float move,float px){
    float m=silhouette(glyph,lod);
    if(move<.44*px)return m;
    float reach=max(1.,move*1.35*uExtent.x/uLogo.z);
    float near=textureLod(uMark,glyph,log2(reach)).r;
    if((near<.0005 && m<.0005)||(near>.9995 && m>.9995))return m;
    int count=int(clamp(3.+1.38*move/px,3.,29.));
    float total=.0;
    for(int i=0;i<29;i++){
        if(i==count)break;
        float t=(float(i)+.5)/float(count);
        vec2 shift=mix(uExposure.xy,uExposure.zw,t);
        vec2 local=(vPoint-vec2(shift.x,uLogo.y))*fit/shift.y+.5;
        total+=silhouette(local,lod);
    }
    return total/float(count);
}
void main(){
    vec2 size=vec2(1920.,1080.);
    vec2 uv=vPoint/size;
    vec2 fit=uExtent/vec2(textureSize(uMark,0));
    vec2 glyph=(vPoint-uLogo.xy)*fit/uLogo.z+.5;
    float px=1920./uOutput.x;
    float lod=clamp(log2(px*uExtent.x/uLogo.z),.0,6.);
    vec2 velocity=vec2(uExposure.z-uExposure.x,.0)+(uExposure.w-uExposure.y)*(vPoint-uLogo.xy)/uLogo.z;
    float move=length(velocity);
    float m=averageCoverage(glyph,fit,lod,move,px);
    // At rest, integrate the original vector silhouette over the same pixel
    // aperture as the adjoining type. Leave the angular exposure of the much
    // larger, travelling mask intact.
    float fine=(1.-smoothstep(.12,.76,move/px))*(1.-smoothstep(124.,190.,uLogo.z));
    if(uOptical.y>1.5&&fine>.0&&max(abs(glyph.x-.5),abs(glyph.y-.5))<.493){
        float pick=max(.0,lod-uOptical.x);
        vec2 step=fit*px/uLogo.z;
        float area=0.;
        if(uOptical.y<2.5){
            for(int i=0;i<2;i++) for(int j=0;j<2;j++)
                area+=.25*silhouette(glyph+step*(vec2(i,j)-.5)*.5,pick);
        }else if(uOptical.y<3.5){
            for(int i=-1;i<2;i++) for(int j=-1;j<2;j++)
                area+=silhouette(glyph+step*vec2(i,j)/3.,pick)/9.;
        }else{
            int n=int(uOptical.y+.5);
            float pitch=1./float(n);
            for(int i=0;i<n;i++) for(int j=0;j<n;j++)
                area+=silhouette(glyph+step*((vec2(i,j)+.5)*pitch-.5),pick)*pitch*pitch;
        }
        m=mix(m,area,fine);
    }
    vec3 live=texture(uPicture,uv).rgb;
    float depth=uLogo.w;
    float blur=log2(max(1.,uExtent.x*(7.1+.71*move)/uLogo.z));
    float polish=log2(max(1.,uExtent.x*(1.71+.81*move)/uLogo.z));
    float paperShadow=silhouette(glyph-vec2(1.7,6.7)*fit*depth/uLogo.z,blur);
    float bevel=silhouette(glyph-vec2(.35,.8)*fit*depth/uLogo.z,polish);
    float bevel2=silhouette(glyph+vec2(.39,.8)*fit*depth/uLogo.z,polish);
    float edge=abs(bevel-bevel2);
    float light=exp2(-pow(abs((vPoint.x+.22*(vPoint.y-540.)-uSurface.z)/243.),2.));
    vec3 paper=uPaper*(1.-paperShadow*uSurface.y*.25);
    paper+=vec3(.065,.049,.028)*light*uSurface.w;
    vec3 ink=mix(uInk,live,uSurface.x);
    ink+=edge*vec3(.19,.132,.093)*uSurface.y*(1.+light);
    ink+=.072*light*uSurface.w;
    float grain=hash12(floor(vPoint))-.5;
    fragColor=vec4(mix(paper,ink,m)+grain*.008*uSurface.y,1.);
}

