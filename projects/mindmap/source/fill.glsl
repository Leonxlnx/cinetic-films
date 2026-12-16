/* Calibrated printing colors of the two channels and their overlap. */
vec3 screen(vec2 rg){
    float y=min(rg.x,rg.y);
    return ink*(1.-max(rg.x,rg.y))+(rg.x-y)*red+(rg.y-y)*green+y*gold;
}
vec3 apertureMatch(float x,float z,float aa){
    float pitch=2.*1340.*1.82/31.*z;
    float center=fract(x/pitch+.5)-.5;
    float roundness=cos(center/.916*3.114);
    float d=(abs(center)-.458)*pitch;
    float alpha=soft(aa,-aa,d);
    float side=exp(-abs(d)*.096/1.82/max(.15,z));
    float spec=exp(-pow(abs((center/.916+.41)/.064),2.));
    float k=sat(alpha*(.98-.074*roundness)+side*.102);
    return screen(vec2(k))+2.*(side*.031+alpha*spec*.079);
}

