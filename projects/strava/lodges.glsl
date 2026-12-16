// The last 450 m of the pass. Walls, eaves, chimney caps and pitched roofs.
#ifdef LODGE_VERTEX
in vec3 location,normal_,pigment;
in vec2 uv0;
in float materialID,serial;
out vec3 spot,wallNormal,materialColor;
out vec2 wallUV;
flat out int kind;
flat out float noiseSeed;
void main(){
    spot=location;
    wallNormal=normal_;
    materialColor=pigment;
    wallUV=uv0;
    kind=int(materialID+.5);
    noiseSeed=serial;
    gl_Position=project(spot);
}
#endif
#ifdef LODGE
in vec3 spot,wallNormal,materialColor;
in vec2 wallUV;
flat in int kind;
flat in float noiseSeed;
out vec4 fragColor;
float litRoom(vec2 st){
    return fract(sin(dot(st,vec2(54.123,231.723))+noiseSeed*44.241)*12355.7723);
}
void main(){
    vec3 n=normalize(wallNormal);
    vec3 albedo=materialColor;
    float d=distance(spot,eye);
    vec3 dir=(spot-eye)/d;
    vec2 uv=wallUV;
    vec2 footprint=fwidth(wallUV);
    vec2 cell=abs(fract(wallUV)-.5);
    float scale=n2uv(spot.xy*2.7+spot.z*.65);
    vec3 highlight=vec3(.0);
    if(kind==0){
        // Recessed windows and rendered walls. Suppress the small panes below 1 px.
        float glass=1.-smoothstep(.16-.5*footprint.x,.179+.5*footprint.x,cell.x);
        glass*=1.-smoothstep(.222-.5*footprint.y,.247+.5*footprint.y,cell.y);
        float casing=1.-smoothstep(.205-.5*footprint.x,.232+.5*footprint.x,cell.x);
        casing*=1.-smoothstep(.262-.5*footprint.y,.292+.5*footprint.y,cell.y);
        float bay=litRoom(floor(uv));
        float vis=1.-smoothstep(.18,.62,max(footprint.x,footprint.y));
        float wall=mix(1.,.72,1.-smoothstep(-.21,.2,uv.y-.18));
        float mullion=1.-smoothstep(.0,.034+footprint.x*.33,cell.x);
        vec3 shade=mix(vec3(.095,.115,.145),vec3(.235,.278,.34),bay);
        albedo*=wall;
        albedo*=mix(1.,.63,casing);
        albedo=mix(albedo,shade,glass*(1.-.52*vis*mullion));
        albedo=mix(materialColor*.81,albedo,vis);
        float gleam=pow(max(.0,dot(reflect(dir,n),sun)),90.);
        highlight+=glass*vis*(.08*bay+.81*gleam)*vec3(.92,.89,.73);
        highlight+=smoothstep(.94,.99,bay)*glass*vis*vec3(.26,.16,.067);
    }else if(kind==1){
        // A fine standing seam follows the ridge. Real roof colours stay in the image.
        vec2 uvNear=(spot.xy*vec2(1.,-1.)+vec2(1200.,1872.))/3072.;
        vec3 roof=texture(valley,uvNear).rgb;
        float panel=abs(fract(uv.x*1.14)-.5);
        float groove=(1.-smoothstep(.0,.039+.55*footprint.x,panel))*(1.-smoothstep(.18,.90,footprint.x));
        albedo=mix(materialColor,roof,.36)*(.98-.22*groove);
        float spec=pow(max(.0,dot(reflect(dir,n),sun)),17.);
        highlight+=vec3(.43,.36,.28)*spec;
    }
    vec2 survey=localUV(spot.xy);
    float ao=texture(sumAO,survey).x;
    float clear=mix(.43,1.,texture(sunmap,survey).x);
    float key=max(.0,dot(n,sun))*clear;
    vec3 ambient=vec3(.375,.46,.54)*(.58+.42*max(.0,n.z));
    vec3 bright=vec3(1.18,.92,.6)*key;
    vec3 col=albedo*(ambient+bright)*mix(.68,1.08,ao)+highlight;
    col*=.944+.106*scale;
    float fog=1.-exp(-d*.000149);
    col=mix(col,atmosphere(dir),fog);
    col+=vec3(.76,.38,.16)*pow(max(.0,dot(dir,sun)),19.)*(.25+fog);
    col=1.09*(col-.31)+.31;
    fragColor=vec4(sat(col*light),sat(d/10000.));
}
#endif
