// Every hinge travels on the corresponding sampled carbon note.
// ctrl.x is the number of frames after the Accept Tab. ctrl.y blends the
// global and local openings. ctrl.z controls the mechanical wave.
uniform vec3 ctrl;
float arrivalOf(float strip){
    return 302.+46.*pow(clamp(strip/11.,.0,1.),1.16);
}
float leadingEdge(float frame,float strip,float t,float s){
    float onset=arrivalOf(strip)+s*.86;
    return frame-onset-6.*t;
}
