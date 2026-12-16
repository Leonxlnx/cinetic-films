uniform vec4 folder;
uniform vec4 board;
uniform vec2 wings;
float boxDistance(vec2 p,vec2 halfSize){
    vec2 d=abs(p)-halfSize;
    return min(.0,max(d.x,d.y))+length(max(d,.0));
}
float paperShade(vec3 point){
    if(board.w<=.0)return 1.;
    vec3 p=point-folder.xyz;
    vec3 key=vec3(-.413,.326,1.);
    float tile=board.x;
    float rear=0.;
    if(p.z < -board.y-.001){
        vec2 projection=p.xy+key.xy*(-board.y-p.z);
        float d=boxDistance(projection,vec2(.5*tile));
        rear=1.-smoothstep(-.032,.083,d);
    }
    float a=folder.w+.461*board.z;
    vec3 spine=vec3(-tile*.5-board.y*sin(folder.w),.0,-board.y*cos(folder.w));
    vec3 N=vec3(-sin(a),.0,-cos(a));
    vec3 T=vec3(-cos(a),.0,sin(a));
    float incidence=dot(key,N);
    float gate=.0;
    if(abs(incidence)>.026){
        float t=dot(spine-p,N)/incidence;
        vec3 hit=p+t*key-spine;
        float d=boxDistance(vec2(dot(T,hit)-tile*.5,hit.y),vec2(tile*.5));
        float blur=.023+.047*abs(t);
        gate=(1.-smoothstep(-blur,blur,d))*smoothstep(-.006,.052,t);
    }
    float occlusion=max(.776*rear,.659*gate);
    return 1.-occlusion;
}
