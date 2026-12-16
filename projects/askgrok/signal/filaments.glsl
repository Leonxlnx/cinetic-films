in vec3 dye;
in float lift;
void main(){
    float alpha=max(.0,lift*(exp(-.77*dot(st,st))-.0118));
    fragColor=vec4(alpha*dye,0.);
}
